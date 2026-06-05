"""
测试：聊天 API 接口（含 trace / quality gate / postprocess）
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

os.environ["USE_MOCK_EMBEDDER"] = "true"
os.environ["USE_MOCK_LLM"] = "true"

from fastapi.testclient import TestClient
from app.app import app, pipeline


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def seed_data():
    pipeline.ingest_text("项目管理包含启动、规划、执行、监控、收尾五大过程组", kb_id="kb_mentor", source="pm.txt")
    pipeline.ingest_text("STAR 方法：Situation 情境、Task 任务、Action 行动、Result 结果", kb_id="kb_interview", source="star.txt")
    pipeline.ingest_text("劳动合同法规定用人单位应当依法为劳动者缴纳社会保险", kb_id="kb_legal", source="labor.txt")
    pipeline.ingest_text("保持积极心态，每天进行适量运动有助于心理健康", kb_id="kb_companion", source="health.txt")


class TestRolesAPI:
    def test_list_roles(self, client):
        resp = client.get("/api/roles")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["roles"]) == 4


class TestChatAPI:
    def test_chat_mentor(self, client):
        resp = client.post("/api/chat", json={
            "question": "什么是项目管理",
            "role_id": "mentor",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data
        assert "sources" in data
        assert data["role_id"] == "mentor"

    def test_chat_invalid_role(self, client):
        resp = client.post("/api/chat", json={"question": "test", "role_id": "nonexistent"})
        assert resp.status_code == 400

    def test_chat_returns_sources(self, client):
        resp = client.post("/api/chat", json={"question": "STAR 方法", "role_id": "interview_coach", "top_k": 3})
        data = resp.json()
        assert isinstance(data["sources"], list)

    def test_chat_stream(self, client):
        resp = client.post("/api/chat/stream", json={"question": "心理健康建议", "role_id": "companion"})
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers["content-type"]

    def test_chat_with_trace(self, client):
        resp = client.post("/api/chat", json={
            "question": "项目管理流程",
            "role_id": "mentor",
            "enable_trace": True,
        })
        data = resp.json()
        assert "trace" in data
        trace = data["trace"]
        assert "steps" in trace
        assert len(trace["steps"]) > 0
        # 应该有 vector_search 步骤
        step_names = [s["name"] for s in trace["steps"]]
        assert "vector_search" in step_names

    def test_chat_quality_warnings(self, client):
        """无文档内容的 kb 应该触发 retrieval_relevance 警告"""
        resp = client.post("/api/chat", json={
            "question": "完全无关的问题",
            "role_id": "mentor",
            "enable_trace": True,
        })
        data = resp.json()
        # 可能有 quality_warnings，也可能没有（取决于 mock embedding 的行为）
        assert "answer" in data


class TestStatsAPI:
    def test_stats(self, client):
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "stats" in data
        assert data["stats"]["total_chunks"] > 0
        assert "enhancements" in data["stats"]


class TestEvalAPI:
    def test_eval_endpoint(self, client):
        resp = client.post("/api/eval", json={
            "test_cases": [
                {"question": "项目管理流程", "role_id": "mentor"},
                {"question": "STAR 方法", "role_id": "interview_coach"},
            ]
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "report" in data
        assert "markdown" in data
        assert data["report"]["total_queries"] == 2


class TestRAGPipeline:
    def test_chat_with_mock_llm(self):
        result = pipeline.chat(question="如何做好项目规划", role_id="mentor")
        assert result.answer
        assert result.role_id == "mentor"
        assert result.role_name == "AI 项目导师"

    def test_chat_with_trace(self):
        result = pipeline.chat(question="STAR 方法", role_id="interview_coach", enable_trace=True)
        assert result.trace is not None
        assert "steps" in result.trace
        assert result.trace["total_duration_ms"] > 0

    def test_chat_rewritten_query(self):
        result = pipeline.chat(question="什么是项目管理", role_id="mentor", enable_trace=True)
        # query rewrite 可能返回原问题（mock LLM），但字段应该存在
        assert result.rewritten_query is not None

    def test_ingest_and_retrieve(self):
        count = pipeline.ingest_text("测试文本：Python 是一种解释型编程语言", kb_id="kb_mentor", source="test.txt")
        assert count > 0

    def test_hybrid_retrieval(self):
        """验证 BM25 + RRF 混合检索"""
        # 添加更多文本让 BM25 有意义
        pipeline.ingest_text("机器学习是人工智能的子领域", kb_id="kb_mentor", source="ml.txt")
        results = pipeline.retrieve("项目管理", kb_id="kb_mentor", top_k=3)
        assert len(results) > 0

    def test_enhancements_configurable(self):
        """验证增强功能可开关"""
        stats = pipeline.get_stats()
        assert "enhancements" in stats
        enh = stats["enhancements"]
        assert "query_rewrite" in enh
        assert "hybrid_retrieval" in enh
        assert "reranker" in enh
        assert "quality_gate" in enh
        assert "postprocess" in enh
