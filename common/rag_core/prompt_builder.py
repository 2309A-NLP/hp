from __future__ import annotations


def build_answer_prompt(query: str, contexts: list[dict]) -> str:
    source_lines = []
    for index, context in enumerate(contexts, start=1):
        source_lines.append(f"[{index}] {context.get('text', '')}\n来源: {context.get('source', 'unknown')}")
    joined_context = "\n\n".join(source_lines)
    return f"请根据以下检索结果回答问题，并保留来源。\n问题：{query}\n\n上下文：\n{joined_context}"
