import pytest

pytestmark = pytest.mark.fast
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app
import app.services.chat_service as chat_service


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


def fake_lawyer_role():
    """
    构造一个假的法律顾问角色。
    这样测试不依赖数据库里的 role_id=3 是否存在。
    """
    return SimpleNamespace(
        id=3,
        name="法律顾问",
        role_type="lawyer",
        type="lawyer",
        kb_id="abc123",
        description="专业法律顾问，基于提供的法律条文提供参考意见，包含法律免责声明。",
        system_prompt="你是一名专业法律顾问，基于知识库资料回答法律问题。"
    )


def fake_legal_cards(count: int = 5):
    """
    构造假的知识库检索结果。
    text 里必须包含“个人信息”，这样 _filter_relevant_cards 才会认为它和问题相关。
    """
    cards = []

    for i in range(count):
        cards.append(
            {
                "file_name": "mock_personal_info_law.pdf",
                "page_num": i + 1,
                "text": (
                    "第四条 个人信息是以电子或者其他方式记录的与已识别或者"
                    "可识别的自然人有关的各种信息，不包括匿名化处理后的信息。"
                ),
                "kb_id": "abc123",
                "score": 0.95 - i * 0.01,
            }
        )

    return cards


def fake_unrelated_legal_cards(count: int = 5):
    """
    构造假的无关法律资料。
    注意：这里不要出现“高血压”“咖啡”“血压”“降压药”等关键词，
    这样高血压问题会被过滤成 no_relevant_context。
    """
    cards = []

    for i in range(count):
        cards.append(
            {
                "file_name": "mock_contract_law.pdf",
                "page_num": i + 1,
                "text": "合同当事人应当按照约定全面履行自己的义务。",
                "kb_id": "abc123",
                "score": 0.88 - i * 0.01,
            }
        )

    return cards


def apply_common_mocks(monkeypatch):
    """
    统一打 mock：
    - get_role_by_id：不查真实数据库
    - call_llm：不调真实 MiMo
    - add_message：不写 Redis
    """

    def mock_get_role_by_id(db, role_id):
        if role_id == 3:
            return fake_lawyer_role()

        return None

    def mock_call_llm(prompt: str, role_type: str, context_cards: list):
        return {
            "answer": "【Mock 回答】个人信息是与已识别或者可识别自然人有关的信息。",
            "success": True,
            "provider": "mock",
            "error": None,
        }

    def mock_add_message(session_id: str, role: str, content: str):
        return None

    monkeypatch.setattr(chat_service, "get_role_by_id", mock_get_role_by_id)
    monkeypatch.setattr(chat_service, "call_llm", mock_call_llm)
    monkeypatch.setattr(chat_service, "add_message", mock_add_message)


def test_fast_mock_law_question_should_answer_with_references(monkeypatch):
    """
    快速 mock 测试 1：
    法律问题应该命中 fake references，并返回 answer_with_references。
    不连接 Milvus，不调用 MiMo。
    """
    apply_common_mocks(monkeypatch)

    def mock_retriever_search(query: str, top_k: int, kb_id=None):
        return fake_legal_cards(count=top_k)

    monkeypatch.setattr(chat_service, "retriever_search", mock_retriever_search)

    payload = {
        "session_id": "fast_mock_law_case",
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
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False

    assert debug_trace["raw_retrieved_count"] == 5
    assert debug_trace["filtered_count"] == 5
    assert debug_trace["final_context_count"] == 5
    assert debug_trace["references_count"] == 5

    assert len(data["references"]) == 5

    assert debug_trace["provider"] == "mock"
    assert debug_trace["llm_success"] is True
    assert debug_trace["error"] is None

    assert debug_trace["max_evidence_score"] is not None
    assert debug_trace["min_evidence_score"] is not None
    assert debug_trace["avg_evidence_score"] is not None
    assert debug_trace["evidence_warning"] is None

    assert "Mock 回答" in data["answer"]


def test_fast_mock_unrelated_question_should_skip_llm(monkeypatch):
    """
    快速 mock 测试 2：
    无关问题应该被过滤掉，final_context_count=0，并跳过 LLM。
    这个测试能证明 Day65 的提前返回分支正常。
    """
    apply_common_mocks(monkeypatch)

    def mock_retriever_search(query: str, top_k: int, kb_id=None):
        return fake_unrelated_legal_cards(count=top_k)

    def mock_call_llm_should_not_be_called(prompt: str, role_type: str, context_cards: list):
        raise AssertionError("这个测试不应该调用 LLM")

    monkeypatch.setattr(chat_service, "retriever_search", mock_retriever_search)
    monkeypatch.setattr(chat_service, "call_llm", mock_call_llm_should_not_be_called)

    payload = {
        "session_id": "fast_mock_no_context_case",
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
    assert debug_trace["retrieval_scope"] == "role_kb"
    assert debug_trace["used_global_fallback"] is False

    assert debug_trace["raw_retrieved_count"] == 5
    assert debug_trace["filtered_count"] == 0
    assert debug_trace["final_context_count"] == 0
    assert debug_trace["references_count"] == 0

    assert data["references"] == []

    assert debug_trace["provider"] == "skipped"
    assert debug_trace["llm_success"] is False
    assert debug_trace["error"] == "no_relevant_context"

    assert debug_trace["max_evidence_score"] is None
    assert debug_trace["min_evidence_score"] is None
    assert debug_trace["avg_evidence_score"] is None
    assert debug_trace["evidence_warning"] == "no_references"

    assert data["prompt_used"] == ""


def test_fast_mock_role_not_found(monkeypatch):
    """
    快速 mock 测试 3：
    role_id 不存在时，应该直接 role_not_found。
    不检索，不调用 LLM。
    """
    apply_common_mocks(monkeypatch)

    def mock_retriever_search_should_not_be_called(query: str, top_k: int, kb_id=None):
        raise AssertionError("角色不存在时不应该检索")

    def mock_call_llm_should_not_be_called(prompt: str, role_type: str, context_cards: list):
        raise AssertionError("角色不存在时不应该调用 LLM")

    monkeypatch.setattr(chat_service, "retriever_search", mock_retriever_search_should_not_be_called)
    monkeypatch.setattr(chat_service, "call_llm", mock_call_llm_should_not_be_called)

    payload = {
        "session_id": "fast_mock_role_not_found_case",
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

    assert debug_trace["provider"] is None
    assert debug_trace["llm_success"] is None
    assert debug_trace["error"] == "角色不存在"

    assert debug_trace["evidence_warning"] == "no_references"


def test_fast_mock_top_k_should_limit_references(monkeypatch):
    """
    快速 mock 测试 4：
    top_k=2 时，references_count 不应该超过 2。
    """
    apply_common_mocks(monkeypatch)

    def mock_retriever_search(query: str, top_k: int, kb_id=None):
        return fake_legal_cards(count=top_k)

    monkeypatch.setattr(chat_service, "retriever_search", mock_retriever_search)

    payload = {
        "session_id": "fast_mock_top_k_case",
        "role_id": 3,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 2,
        "use_rerank": False,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert debug_trace["decision"] == "answer_with_references"
    assert debug_trace["top_k"] == 2
    assert debug_trace["recall_num"] == 2

    assert debug_trace["raw_retrieved_count"] == 2
    assert debug_trace["filtered_count"] == 2
    assert debug_trace["final_context_count"] == 2
    assert debug_trace["references_count"] == 2

    assert len(data["references"]) == 2

    assert debug_trace["provider"] == "mock"
    assert debug_trace["llm_success"] is True


def test_fast_mock_rerank_true_should_use_rerank(monkeypatch):
    """
    快速 mock 测试 5：
    use_rerank=true 时，应该调用 rerank，并且 recall_num = top_k * 3。
    """
    apply_common_mocks(monkeypatch)

    rerank_called = {"value": False}

    def mock_retriever_search(query: str, top_k: int, kb_id=None):
        # use_rerank=True 且 top_k=3 时，chat_service 会传 recall_num=9
        assert top_k == 9
        return fake_legal_cards(count=9)

    def mock_rerank(query: str, candidates: list, top_n: int):
        rerank_called["value"] = True
        assert top_n == 3
        return candidates[:top_n]

    monkeypatch.setattr(chat_service, "retriever_search", mock_retriever_search)
    monkeypatch.setattr(chat_service, "rerank", mock_rerank)

    payload = {
        "session_id": "fast_mock_rerank_case",
        "role_id": 3,
        "query": "什么是个人信息？",
        "history": "",
        "top_k": 3,
        "use_rerank": True,
    }

    data = post_chat(payload)
    debug_trace = data["debug_trace"]

    assert rerank_called["value"] is True

    assert debug_trace["decision"] == "answer_with_references"
    assert debug_trace["use_rerank"] is True
    assert debug_trace["top_k"] == 3
    assert debug_trace["recall_num"] == 9

    assert debug_trace["raw_retrieved_count"] == 9
    assert debug_trace["filtered_count"] == 9
    assert debug_trace["final_context_count"] == 3
    assert debug_trace["references_count"] == 3

    assert len(data["references"]) == 3

    assert debug_trace["provider"] == "mock"
    assert debug_trace["llm_success"] is True
    assert debug_trace["error"] is None