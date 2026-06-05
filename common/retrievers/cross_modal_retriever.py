from __future__ import annotations

from common.retrievers.vector_retriever import VectorRetriever


class CrossModalRetriever:
    def __init__(self, vector_retriever: VectorRetriever) -> None:
        self.vector_retriever = vector_retriever

    def search(self, collection_name: str, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return self.vector_retriever.search(collection_name, query_vector, top_k=top_k)
