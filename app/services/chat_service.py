from sqlalchemy.orm import Session

from app.rag.retriever import search as retriever_search
from app.rag.reranker import rerank
from app.services.prompt_builder import build_prompt
from app.services.llm_service import call_llm
from app.services.role_service import get_role_by_id
from app.services.memory_service import add_message


def _get_role_type(role) -> str:
    """
    兼容不同字段名：
    有些项目角色字段叫 type，有些叫 role_type。
    """
    return getattr(role, "type", None) or getattr(role, "role_type", None) or "general"


def _safe_retriever_search(query: str, top_k: int, kb_id=None):
    """
    兼容不同版本的 retriever.search。

    有的版本支持：
        search(query=query, top_k=top_k, kb_id=kb_id)

    有的版本只支持：
        search(query=query, top_k=top_k)

    这里只捕获 TypeError，因为 TypeError 通常代表参数不兼容。
    其他错误不要吞掉，直接暴露出来，方便定位真实问题。
    """
    if kb_id:
        try:
            return retriever_search(
                query=query,
                top_k=top_k,
                kb_id=kb_id
            )
        except TypeError:
            return retriever_search(
                query=query,
                top_k=top_k
            )

    return retriever_search(
        query=query,
        top_k=top_k
    )


def _extract_query_keywords(query: str):
    """
    简单提取问题关键词。
    目的：过滤明显无关的 RAG 结果。

    例如：
    什么是个人信息？ -> 个人信息
    处理个人信息需要遵循哪些原则？ -> 处理 / 个人信息 / 原则
    高血压能不能喝咖啡？ -> 高血压 / 咖啡
    """
    if not query:
        return []

    stop_words = [
        "什么", "是否", "是不是", "有没有", "需要", "哪些", "怎么",
        "如何", "能不能", "可以", "吗", "呢", "啊", "的", "了",
        "请问", "一下", "这个", "那个", "以及", "和", "或", "与"
    ]

    keywords = []

    important_terms = [
        "个人信息",
        "敏感个人信息",
        "处理个人信息",
        "个人信息处理者",
        "同意",
        "撤回同意",
        "公开",
        "删除",
        "更正",
        "查阅",
        "复制",
        "转移",
        "原则",
        "合法",
        "正当",
        "必要",
        "诚信",
        "告知",
        "处理目的",
        "保存期限",
        "安全措施",
        "高血压",
        "咖啡",
        "血压",
        "降压药"
    ]

    for term in important_terms:
        if term in query:
            keywords.append(term)

    cleaned = query

    for word in stop_words:
        cleaned = cleaned.replace(word, " ")

    for char in ["？", "?", "，", ",", "。", ".", "：", ":", "；", ";", "！", "!"]:
        cleaned = cleaned.replace(char, " ")

    for item in cleaned.split():
        item = item.strip()
        if len(item) >= 2:
            keywords.append(item)

    unique_keywords = []

    for keyword in keywords:
        if keyword and keyword not in unique_keywords:
            unique_keywords.append(keyword)

    return unique_keywords


def _filter_relevant_cards(query: str, cards: list):
    """
    过滤明显不相关的检索结果。

    规则：
    - 如果 query 的关键词能在资料 text 中命中，保留。
    - 如果一个都命不中，说明这个问题和当前知识库大概率无关，返回空。
    """
    if not cards:
        return []

    keywords = _extract_query_keywords(query)

    if not keywords:
        return cards

    relevant_cards = []

    for card in cards:
        text = card.get("text", "") or ""

        hit = False

        for keyword in keywords:
            if keyword in text:
                hit = True
                break

        if hit:
            relevant_cards.append(card)

    return relevant_cards


def _build_decision(
    llm_result: dict,
    answer: str,
    raw_retrieved_count: int,
    filtered_count: int,
    final_context_count: int,
    references_count: int
) -> str:
    """
    标准化 decision。

    目的：
    不再只用 answer / empty_answer 这种粗略判断，
    而是明确区分：
    - LLM 调用失败
    - 完全没检索到
    - 检索到了但过滤后没有相关资料
    - 没有 context
    - 带 references 的回答
    - 不带 references 的回答
    """
    if not llm_result.get("success"):
        return "llm_error"

    if raw_retrieved_count == 0:
        return "no_retrieval_result"

    if raw_retrieved_count > 0 and filtered_count == 0:
        return "no_relevant_context"

    if final_context_count == 0:
        return "no_context"

    if references_count > 0 and answer:
        return "answer_with_references"

    if answer:
        return "answer_without_references"

    return "empty_answer"


def _build_evidence_stats(references: list):
    """
    Day67：计算引用证据质量。

    目的：
    不只看有没有 references，还要看 references 的 score 是否足够高。
    当前先只做 debug_trace 提醒，不拦截回答。
    """
    evidence_scores = []

    for ref in references:
        score = ref.get("score")

        if isinstance(score, (int, float)):
            evidence_scores.append(score)

    max_evidence_score = max(evidence_scores) if evidence_scores else None
    min_evidence_score = min(evidence_scores) if evidence_scores else None
    avg_evidence_score = (
        round(sum(evidence_scores) / len(evidence_scores), 4)
        if evidence_scores
        else None
    )

    evidence_warning = None

    if not references:
        evidence_warning = "no_references"
    elif max_evidence_score is not None and max_evidence_score < 0.5:
        evidence_warning = "low_evidence_score"

    return {
        "max_evidence_score": max_evidence_score,
        "min_evidence_score": min_evidence_score,
        "avg_evidence_score": avg_evidence_score,
        "evidence_warning": evidence_warning
    }


def chat(
    db: Session,
    session_id: str,
    role_id: int,
    query: str,
    history: str = "",
    top_k: int = 5,
    use_rerank: bool = True
):
    """
    完整聊天服务：
    查角色 → 检索知识库 → 过滤无关资料 → 可选重排 → 拼 Prompt → 调 LLM → 写入记忆 → 返回结果
    """

    # 1. 获取角色信息
    role = get_role_by_id(db, role_id)

    if not role:
        references = []
        evidence_stats = _build_evidence_stats(references)

        return {
            "answer": "角色不存在",
            "session_id": session_id,
            "role": None,
            "role_name": None,
            "references": references,
            "llm": None,
            "history_used": "",
            "prompt_used": "",
            "debug_trace": {
                "decision": "role_not_found",
                "role_id": role_id,
                "role_name": None,
                "role_type": None,
                "kb_id": None,
                "query": query,
                "top_k": top_k,
                "use_rerank": use_rerank,
                "recall_num": None,
                "retrieval_scope": None,
                "used_global_fallback": False,
                "route_warning": None,
                "raw_retrieved_count": 0,
                "filtered_count": 0,
                "final_context_count": 0,
                "references_count": 0,
                "max_evidence_score": evidence_stats["max_evidence_score"],
                "min_evidence_score": evidence_stats["min_evidence_score"],
                "avg_evidence_score": evidence_stats["avg_evidence_score"],
                "evidence_warning": evidence_stats["evidence_warning"],
                "provider": None,
                "llm_success": None,
                "error": "角色不存在"
            }
        }

    role_type = _get_role_type(role)
    role_name = getattr(role, "name", None)
    role_kb_id = getattr(role, "kb_id", None)

    # 2. 计算召回数量
    recall_num = top_k * 3 if use_rerank else top_k

    # 3. 检索知识库
    #
    # Day64：
    # 有 kb_id 的角色，只查自己的知识库。
    # 没有 kb_id 的通用角色，才允许查 global。
    candidates = []
    retrieval_scope = "none"
    used_global_fallback = False

    if role_kb_id:
        candidates = _safe_retriever_search(
            query=query,
            top_k=recall_num,
            kb_id=role_kb_id
        )
        retrieval_scope = "role_kb"
        used_global_fallback = False
    else:
        candidates = _safe_retriever_search(
            query=query,
            top_k=recall_num,
            kb_id=None
        )
        retrieval_scope = "global"
        used_global_fallback = False

    raw_retrieved_count = len(candidates) if candidates else 0

    # 4. 过滤明显无关的检索结果
    #
    # 目的：
    # 防止“高血压能不能喝咖啡”这种问题也检索出个人信息保护法 PDF。
    filtered_candidates = _filter_relevant_cards(query, candidates)
    filtered_count = len(filtered_candidates) if filtered_candidates else 0

    # 5. 可选重排
    if use_rerank and filtered_candidates:
        final_cards = rerank(
            query=query,
            candidates=filtered_candidates,
            top_n=top_k
        )
    else:
        final_cards = filtered_candidates[:top_k] if filtered_candidates else []

    final_context_count = len(final_cards) if final_cards else 0

    # 6. Day65：如果没有可用知识库资料，不再调用 LLM
    if final_context_count == 0:
        references = []
        references_count = 0
        evidence_stats = _build_evidence_stats(references)

        fake_llm_result = {
            "answer": "当前知识库没有检索到与该问题相关的资料，无法基于知识库回答。你可以换一个和当前角色知识库相关的问题，或者先上传对应领域的资料。",
            "success": False,
            "provider": "skipped",
            "error": "no_relevant_context"
        }

        # 这里故意给 _build_decision 传 {"success": True}
        # 因为这不是 LLM 调用失败，而是我们主动跳过了 LLM。
        decision = _build_decision(
            llm_result={"success": True},
            answer=fake_llm_result["answer"],
            raw_retrieved_count=raw_retrieved_count,
            filtered_count=filtered_count,
            final_context_count=final_context_count,
            references_count=references_count
        )

        route_warning = None

        debug_trace = {
            "decision": decision,
            "role_id": role_id,
            "role_name": role_name,
            "role_type": role_type,
            "kb_id": role_kb_id,
            "query": query,
            "top_k": top_k,
            "use_rerank": use_rerank,
            "recall_num": recall_num,
            "retrieval_scope": retrieval_scope,
            "used_global_fallback": used_global_fallback,
            "route_warning": route_warning,
            "raw_retrieved_count": raw_retrieved_count,
            "filtered_count": filtered_count,
            "final_context_count": final_context_count,
            "references_count": references_count,
            "max_evidence_score": evidence_stats["max_evidence_score"],
            "min_evidence_score": evidence_stats["min_evidence_score"],
            "avg_evidence_score": evidence_stats["avg_evidence_score"],
            "evidence_warning": evidence_stats["evidence_warning"],
            "provider": fake_llm_result.get("provider"),
            "llm_success": fake_llm_result.get("success"),
            "error": fake_llm_result.get("error")
        }

        return {
            "answer": fake_llm_result["answer"],
            "session_id": session_id,
            "role": role_type,
            "role_name": role_name,
            "references": references,
            "llm": {
                "success": fake_llm_result.get("success"),
                "provider": fake_llm_result.get("provider"),
                "error": fake_llm_result.get("error")
            },
            "history_used": history if history else "",
            "prompt_used": "",
            "debug_trace": debug_trace
        }

    # 7. 调试阶段先不使用 Redis 历史，避免 default_session 污染测试结果
    #
    # 如果前端传了 history，就用前端传的。
    # 如果前端没传，就保持空字符串。
    final_history = history if history else ""

    # 8. 构建 Prompt
    #
    # 必须把 final_cards 作为 contexts 传给 prompt_builder。
    # 这样 PDF 检索内容才会进入 prompt_used。
    prompt = build_prompt(
        role=role,
        query=query,
        history=final_history,
        contexts=final_cards
    )

    # 9. 调用 LLM
    llm_result = call_llm(
        prompt=prompt,
        role_type=role_type,
        context_cards=final_cards
    )

    if not isinstance(llm_result, dict):
        llm_result = {
            "answer": "",
            "success": False,
            "provider": None,
            "error": "llm_result 不是 dict"
        }

    answer = llm_result.get("answer", "")

    # 10. 写入 Redis 会话记忆
    #
    # 注意：
    # 当前版本不读取 Redis 历史，只写入。
    # 这样测试时不会被 default_session 的旧对话污染。
    add_message(session_id, "user", query)
    add_message(session_id, "assistant", answer)

    # 11. 整理引用来源
    references = [
        {
            "file_name": card.get("file_name"),
            "page_num": card.get("page_num"),
            "text": card.get("text", "")[:300],
            "kb_id": card.get("kb_id"),
            "score": card.get("score")
        }
        for card in final_cards
    ]

    references_count = len(references)

    # 12. Day67：计算引用证据质量
    evidence_stats = _build_evidence_stats(references)

    # 13. 标准化 decision
    decision = _build_decision(
        llm_result=llm_result,
        answer=answer,
        raw_retrieved_count=raw_retrieved_count,
        filtered_count=filtered_count,
        final_context_count=final_context_count,
        references_count=references_count
    )

    # 14. 路由提醒
    #
    # Day64 之后，有 kb_id 的角色不再 fallback 到 global。
    # 所以正常情况下 route_warning 应该是 None。
    route_warning = None

    if used_global_fallback:
        route_warning = "role_kb_empty_or_kb_id_mismatch"

    # 15. debug_trace 链路检查报告
    debug_trace = {
        "decision": decision,
        "role_id": role_id,
        "role_name": role_name,
        "role_type": role_type,
        "kb_id": role_kb_id,
        "query": query,
        "top_k": top_k,
        "use_rerank": use_rerank,
        "recall_num": recall_num,
        "retrieval_scope": retrieval_scope,
        "used_global_fallback": used_global_fallback,
        "route_warning": route_warning,
        "raw_retrieved_count": raw_retrieved_count,
        "filtered_count": filtered_count,
        "final_context_count": final_context_count,
        "references_count": references_count,
        "max_evidence_score": evidence_stats["max_evidence_score"],
        "min_evidence_score": evidence_stats["min_evidence_score"],
        "avg_evidence_score": evidence_stats["avg_evidence_score"],
        "evidence_warning": evidence_stats["evidence_warning"],
        "provider": llm_result.get("provider"),
        "llm_success": llm_result.get("success"),
        "error": llm_result.get("error")
    }

    return {
        "answer": answer,
        "session_id": session_id,
        "role": role_type,
        "role_name": role_name,
        "references": references,
        "llm": {
            "success": llm_result.get("success"),
            "provider": llm_result.get("provider"),
            "error": llm_result.get("error")
        },
        "history_used": final_history,
        "prompt_used": prompt,
        "debug_trace": debug_trace
    }