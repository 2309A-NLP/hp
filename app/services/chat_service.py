from sqlalchemy.orm import Session
from app.rag.retriever import search as retriever_search
from app.rag.reranker import rerank
from app.services.prompt_builder import build_prompt
from app.services.llm_service import call_llm
from app.services.role_service import get_role_by_id
import logging

logger = logging.getLogger(__name__)

def chat(
    db: Session,
    role_id: int,
    query: str,
    history: str = "",
    top_k: int = 5,
    use_rerank: bool = True
):
    logger.info("进入 chat 函数")

    # 1. 获取角色
    role = get_role_by_id(db, role_id)
    if not role:
        return {"answer": "角色不存在", "references": []}

    # 2. 检索
    recall_num = top_k * 3 if use_rerank else top_k
    candidates = retriever_search(query=query, top_k=recall_num)

    logger.info(f"检索到 {len(candidates)} 条候选")

    # 3. rerank
    if use_rerank and candidates:
        final_cards = rerank(query=query, candidates=candidates, top_n=top_k)
    else:
        final_cards = candidates[:top_k]

    # 4. 相似度过滤（Day 11 核心）
    score_threshold = 0.75

    if final_cards:
        top_score = final_cards[0].get("score", 0)
        logger.info(f"最高相似度: {top_score}")

        if top_score < score_threshold:
            logger.info("相似度太低，不使用 RAG")
            final_cards = []

    # 5. 拼 context
    context_text = "\n".join(
        [f"《{c['file_name']}》第{c['page_num']}页：{c['text']}" for c in final_cards]
    )

    # 6. 拼 prompt
    prompt = build_prompt(
        db=db,
        role_id=role_id,
        query=query,
        history=history,
        context=context_text
    )

    # 7. 调模型
    answer = call_llm(prompt=prompt, role_type=role.type, context_cards=final_cards)

    # 8. 引用
    references = [
        {
            "file_name": c["file_name"],
            "page_num": c["page_num"],
            "text": c["text"][:100]
        }
        for c in final_cards
    ]

    return {
        "answer": answer,
        "role": role.type,
        "role_name": role.name,
        "references": references,
        "prompt_used": prompt
    }