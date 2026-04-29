from sqlalchemy.orm import Session
from app.rag.retriever import search as retriever_search
from app.rag.reranker import rerank
from app.services.prompt_builder import build_prompt
from app.services.llm_service import call_llm
from app.services.role_service import get_role_by_id
from app.core.config import settings
from app.core.config import settings
from app.services.memory_service import get_history, add_message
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
    score_threshold = settings.RAG_SCORE_THRESHOLD      
    if final_cards:
        top_score = final_cards[0].ge
        
        ("score", 0)
        if top_score < score_threshold:
            final_cards = []

    # 5. 拼接 context
    context_text = "\n".join([
        f"《{c['file_name']}》第{c['page_num']}页：{c['text']}"
        for c in final_cards
    ])

    # 6. 构建 Prompt
    # 6. 读取 Redis 历史
    redis_history = get_history(session_id)

    # 如果前端传了 history，就优先用前端的；否则用 Redis 的
    final_history = history if history else redis_history

    # 7. 构建 Prompt
    prompt = build_prompt(
        db=db,
        role_id=role_id,
        query=query,
        history=final_history,
        context=context_text
    )

    # 7. 调用 LLM
    llm_result = call_llm(
        prompt=prompt,
        role_type=role.type,
        context_cards=final_cards
    )

    answer = llm_result["answer"]

    # 写入 Redis 会话记忆
    add_message(session_id, "user", query)
    add_message(session_id, "assistant", answer)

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
        "session_id": session_id,
        "llm": {
            "success": llm_result["success"],
            "provider": llm_result["provider"],
            "error": llm_result["error"]
        },
        "prompt_used": prompt
    }