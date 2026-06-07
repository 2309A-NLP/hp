from __future__ import annotations

from typing import Any

from common.rag_core.citation_builder import build_citations
from common.rag_core.prompt_builder import build_answer_prompt


def answer_with_context(query: str, contexts: list[dict], llm_client: Any) -> dict:
    prompt = build_answer_prompt(query, contexts)
    answer = llm_client.complete(prompt)
    return {"answer": answer, "citations": build_citations(contexts), "contexts": contexts}
