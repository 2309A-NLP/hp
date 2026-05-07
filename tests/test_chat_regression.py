import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.integration
client = TestClient(app)


def get_data(response_json: dict):
    """
    兼容你的统一响应格式：

    {
      "code": 200,
      "message": "success",
      "data": {...},
      "trace_id": "..."
    }

    如果有 data，就取 data。
    如果没有 data，就直接返回 response_json。
    """
    if isinstance(response_json, dict) and isinstance(response_json.get("data"), dict):
        return response_json["data"]

    return response_json


def post_chat(payload: dict):
    response = client.post("/chat", json=payload)

    assert response.status_code == 200

    response_json = response.json()
    data = get_data(response_json)

    assert isinstance(data, dict)
    assert "debug_trace" in data

    return data


def test_law_question_should_answer_with_references():
    """
    法律问题：
    应该命中法律知识库，返回 references，并调用真实 MiMo。
    """
    payload = {
        "session_id": "pytest_law_case",
        "role_id": 3,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 5,
        "use_rerank": False,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert data["role"] == "lawyer"
    assert data["role_name"] == "法律顾问"

    assert debug_trace["decision"] == "answer_with_references"
    assert debug_trace["role_id"] == 3
    assert debug_trace["role_type"] == "lawyer"
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False
    assert debug_trace["route_warning"] is None

    assert debug_trace["raw_retrieved_count"] > 0
    assert debug_trace["filtered_count"] > 0
    assert debug_trace["final_context_count"] > 0
    assert debug_trace["references_count"] > 0

    assert len(data["references"]) == debug_trace["references_count"]

    # Day67：证据质量检查
    assert debug_trace["max_evidence_score"] is not None
    assert debug_trace["min_evidence_score"] is not None
    assert debug_trace["avg_evidence_score"] is not None
    assert debug_trace["evidence_warning"] is None
    assert debug_trace["max_evidence_score"] >= debug_trace["min_evidence_score"]

    assert debug_trace["provider"] == "mimo"
    assert debug_trace["llm_success"] is True
    assert debug_trace["error"] is None

    assert data["answer"]


def test_unrelated_medical_question_should_skip_llm():
    """
    无关医学问题：
    法律顾问只查法律知识库，过滤后没有相关资料，不应该调用 MiMo。
    """
    payload = {
        "session_id": "pytest_no_context_case",
        "role_id": 3,
        "query": "高血压能不能喝咖啡？",
        "history": "",
        "top_k": 5,
        "use_rerank": False,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert data["role"] == "lawyer"
    assert data["role_name"] == "法律顾问"

    assert debug_trace["decision"] == "no_relevant_context"
    assert debug_trace["role_id"] == 3
    assert debug_trace["role_type"] == "lawyer"
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False

    assert debug_trace["raw_retrieved_count"] >= 0
    assert debug_trace["filtered_count"] == 0
    assert debug_trace["final_context_count"] == 0
    assert debug_trace["references_count"] == 0

    assert data["references"] == []

    # Day65：无资料时跳过 MiMo
    assert debug_trace["provider"] == "skipped"
    assert debug_trace["llm_success"] is False
    assert debug_trace["error"] == "no_relevant_context"

    # Day67：无引用时 evidence_warning 应该是 no_references
    assert debug_trace["max_evidence_score"] is None
    assert debug_trace["min_evidence_score"] is None
    assert debug_trace["avg_evidence_score"] is None
    assert debug_trace["evidence_warning"] == "no_references"

    assert data["prompt_used"] == ""


def test_role_not_found_should_return_role_not_found():
    """
    错误角色：
    role_id 不存在时，不应该检索、不应该调用 LLM。
    """
    payload = {
        "session_id": "pytest_role_not_found_case",
        "role_id": 9999,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 5,
        "use_rerank": False,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert data["answer"] == "角色不存在"
    assert data["role"] is None
    assert data["role_name"] is None
    assert data["references"] == []

    assert debug_trace["decision"] == "role_not_found"
    assert debug_trace["role_id"] == 9999
    assert debug_trace["role_name"] is None
    assert debug_trace["role_type"] is None
    assert debug_trace["kb_id"] is None

    assert debug_trace["raw_retrieved_count"] == 0
    assert debug_trace["filtered_count"] == 0
    assert debug_trace["final_context_count"] == 0
    assert debug_trace["references_count"] == 0

    assert debug_trace["max_evidence_score"] is None
    assert debug_trace["min_evidence_score"] is None
    assert debug_trace["avg_evidence_score"] is None
    assert debug_trace["evidence_warning"] == "no_references"

    assert debug_trace["provider"] is None
    assert debug_trace["llm_success"] is None
    assert debug_trace["error"] == "角色不存在"


def test_top_k_should_limit_references_count():
    """
    Day72 新增测试 1：
    top_k 应该限制最终进入 prompt 和 references 的资料数量。

    这里 top_k=2，所以最终 references_count 不应该超过 2。
    """
    payload = {
        "session_id": "pytest_top_k_case",
        "role_id": 3,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 2,
        "use_rerank": False,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert data["role"] == "lawyer"
    assert data["role_name"] == "法律顾问"

    assert debug_trace["decision"] == "answer_with_references"
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False

    assert debug_trace["top_k"] == 2
    assert debug_trace["recall_num"] == 2

    assert debug_trace["references_count"] > 0
    assert debug_trace["references_count"] <= 2
    assert debug_trace["final_context_count"] <= 2
    assert len(data["references"]) == debug_trace["references_count"]

    assert debug_trace["provider"] == "mimo"
    assert debug_trace["llm_success"] is True
    assert debug_trace["error"] is None

    assert debug_trace["evidence_warning"] is None


def test_use_rerank_true_should_keep_chat_chain_stable():
    """
    Day72 新增测试 2：
    use_rerank=true 时，/chat 链路仍然应该稳定。

    注意：
    这个测试会走 reranker。
    如果失败，说明下一步要专门修 app/rag/reranker.py 或 rerank 调用参数。
    """
    payload = {
        "session_id": "pytest_rerank_case",
        "role_id": 3,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 3,
        "use_rerank": True,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert data["role"] == "lawyer"
    assert data["role_name"] == "法律顾问"

    assert debug_trace["decision"] == "answer_with_references"
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False

    assert debug_trace["use_rerank"] is True
    assert debug_trace["top_k"] == 3
    assert debug_trace["recall_num"] == 9

    assert debug_trace["raw_retrieved_count"] > 0
    assert debug_trace["filtered_count"] > 0
    assert debug_trace["final_context_count"] > 0
    assert debug_trace["references_count"] > 0
    assert debug_trace["references_count"] <= 3

    assert len(data["references"]) == debug_trace["references_count"]

    assert debug_trace["max_evidence_score"] is not None
    assert debug_trace["min_evidence_score"] is not None
    assert debug_trace["avg_evidence_score"] is not None

    assert debug_trace["provider"] == "mimo"
    assert debug_trace["llm_success"] is True
    assert debug_trace["error"] is None

    assert data["answer"]