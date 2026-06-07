from __future__ import annotations

from common.milvus_store.milvus_client import MilvusStoreClient


class VectorRetriever:
    def __init__(self, milvus_client: MilvusStoreClient) -> None:
        self.milvus_client = milvus_client

    def search(self, collection_name: str, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return self.milvus_client.search(collection_name, query_vector, top_k=top_k)
