from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from common.milvus_store.schema import CollectionSchemaSpec
from common.utils.config import load_settings


@dataclass(slots=True)
class MilvusStoreClient:
    uri: str | None = None
    token: str | None = None
    _client: Any | None = None

    def connect(self) -> Any:
        if self._client is not None:
            return self._client
        settings = load_settings()
        self.uri = self.uri or settings.milvus_uri
        self.token = self.token or settings.milvus_token or None
        try:
            from pymilvus import MilvusClient
        except ModuleNotFoundError as exc:
            raise RuntimeError("pymilvus 未安装，请先安装 pymilvus 并启动 Milvus Standalone。") from exc
        self._client = MilvusClient(uri=self.uri, token=self.token)
        return self._client

    def healthcheck(self) -> dict[str, Any]:
        client = self.connect()
        return {"uri": self.uri, "collections": client.list_collections()}

    def create_collection(self, spec: CollectionSchemaSpec, drop_existing: bool = False) -> None:
        client = self.connect()
        if drop_existing and client.has_collection(spec.collection_name):
            client.drop_collection(spec.collection_name)
        if client.has_collection(spec.collection_name):
            return
        client.create_collection(
            collection_name=spec.collection_name,
            dimension=spec.vector_dim,
            auto_id=False,
            enable_dynamic_field=True,
            metric_type="COSINE",
        )

    def reset_collection(self, spec: CollectionSchemaSpec) -> None:
        self.create_collection(spec, drop_existing=True)

    def insert(self, collection_name: str, rows: list[dict]) -> Any:
        client = self.connect()
        result = client.insert(collection_name=collection_name, data=rows)
        client.flush(collection_name=collection_name)
        client.load_collection(collection_name=collection_name)
        return result

    def search(self, collection_name: str, vector: list[float], top_k: int = 5, filter_expr: str = "") -> list[dict]:
        client = self.connect()
        results = client.search(
            collection_name=collection_name,
            data=[vector],
            limit=top_k,
            filter=filter_expr,
            output_fields=["text", "source", "ticket", "page", "chunk_id"],
        )[0]
        normalized: list[dict] = []
        for item in results:
            entity = item.get("entity", {})
            normalized.append(
                {
                    "id": item.get("id"),
                    "score": item.get("distance"),
                    "text": entity.get("text", ""),
                    "source": entity.get("source", ""),
                    "ticket": entity.get("ticket", ""),
                    "page": entity.get("page"),
                    "chunk_id": entity.get("chunk_id"),
                }
            )
        return normalized
