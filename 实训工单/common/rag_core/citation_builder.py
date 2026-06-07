from __future__ import annotations


def build_citations(contexts: list[dict]) -> list[str]:
    return [context.get("source", "unknown") for context in contexts]
