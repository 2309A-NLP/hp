"""
Query Rewrite 模块
简单 LLM-based query rewrite：用 LLM 改写用户问题使其更适合检索。
"""

from typing import Optional


def rewrite_query(question: str, llm=None, role_context: str = "") -> str:
    """
    用 LLM 改写查询，使其更适合向量检索。
    如果没有 llm 或调用失败，直接返回原问题。
    """
    if llm is None:
        return question

    system = "你是查询改写助手。将用户问题改写为更适合向量检索的形式，只输出改写后的查询，不要解释。"
    user = f"原始问题：{question}"
    if role_context:
        user += f"\n角色背景：{role_context}"

    try:
        result = llm.chat(
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.3,
            max_tokens=200,
        )
        rewritten = result.strip().strip('"').strip("'")
        return rewritten if rewritten else question
    except Exception:
        return question
