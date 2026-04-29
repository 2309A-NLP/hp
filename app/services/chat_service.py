from sqlalchemy.orm import Session
from app.rag.retriever import search as retriever_search
from app.rag.reranker import rerank
from app.services.prompt_builder import build_prompt
from app.services.llm_service import call_llm
from app.services.role_service import get_role_by_id


def chat(
    db: Session,
    role_id: int,
    query: str,
    history: str = "",
    top_k: int = 5,
    use_rerank: bool = True
):
    """
    完整聊天服务：检索 → 重排 → 拼 Prompt → 调 LLM → 返回答案与引用
    """
    # 1. 获取角色信息
    role = get_role_by_id(db, role_id)
    if not role:
        return {
            "answer": "角色不存在",
            "role": None,
            "role_name": None,
            "references": [],
            "llm": None,
            "prompt_used": ""
        }

    # 2. 判断是否需要走 RAG
    recall_num = top_k * 3 if use_rerank else top_k
    use_rag_roles = ["doctor", "lawyer", "psychologist"]

    if role.type not in use_rag_roles:
        candidates = []
    elif not role.kb_id:
        candidates = []
    else:
        candidates = retriever_search(
            query=query,
            top_k=recall_num,
            kb_id=role.kb_id
        )

    # 3. 重排
    if use_rerank and candidates:
        final_cards = rerank(query=query, candidates=candidates, top_n=top_k)
    else:
        final_cards = candidates[:top_k]

    # 4. 相似度阈值过滤
    score_threshold = 0.75
    if final_cards:
        top_score = final_cards[0].get("score", 0)
        if top_score < score_threshold:
            final_cards = []

    # 5. 拼接 context
    context_text = "\n".join([
        f"《{c['file_name']}》第{c['page_num']}页：{c['text']}"
        for c in final_cards
    ])

    # 6. 构建 Prompt
    prompt = build_prompt(
        db=db,
        role_id=role_id,
        query=query,
        history=history,
        context=context_text
    )

    # 7. 调用 LLM
    llm_result = call_llm(
        prompt=prompt,
        role_type=role.type,
        context_cards=final_cards
    )

    answer = llm_result["answer"]

    # 8. 整理引用
    references = [
        {
            "file_name": c["file_name"],
            "page_num": c["page_num"],
            "text": c["text"][:100],
            "kb_id": c.get("kb_id"),
            "score": c.get("score")
        }
        for c in final_cards
    ]

    return {
        "answer": answer,
        "role": role.type,
        "role_name": role.name,
        "references": references,
        "llm": {
            "success": llm_result["success"],
            "provider": llm_result["provider"],
            "error": llm_result["error"]
        },
        "prompt_used": prompt
    }