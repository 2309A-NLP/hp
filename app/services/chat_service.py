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
    # 1. 获取角色信息（确定角色类型和知识库绑定）
    role = get_role_by_id(db, role_id)
    if not role:
        return {"answer": "角色不存在", "references": []}
    
    # 2. 检索 + 重排
    recall_num = top_k * 3 if use_rerank else top_k
    # 朋友角色默认不查知识库
    if role.type == "friend":
        candidates = []
    else:
        candidates = retriever_search(
            query=query,
            top_k=recall_num,
            kb_id=role.kb_id
        )    
    if use_rerank and candidates:
        final_cards = rerank(query=query, candidates=candidates, top_n=top_k)
    else:
        final_cards = candidates[:top_k]
    
    # 3. 将卡片内容拼接为上下文文本
    context_text = "\n".join([f"《{c['file_name']}》第{c['page_num']}页：{c['text']}" for c in final_cards])
    
    # 4. 构建完整 Prompt
    prompt = build_prompt(
        db=db,
        role_id=role_id,
        query=query,
        history=history,
        context=context_text
    )
    
    # 5. 调用大模型生成回答（模拟）
    llm_result = call_llm(
        prompt=prompt,
        role_type=role.type,
        context_cards=final_cards
    )

    answer = llm_result["answer"]    
    # 6. 整理引用来源
    references = [{"file_name": c["file_name"], "page_num": c["page_num"], "text": c["text"][:100]} for c in final_cards]
    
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