from __future__ import annotations

# 工单03: PDF 表格解析及检索优化核心流水线

from pathlib import Path
from typing import Any

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.milvus_store.schema import CollectionSchemaSpec
from common.parsers.table_parser import TableParser
from common.rag_core.rag_pipeline import answer_with_context
from common.retrievers.vector_retriever import VectorRetriever
from common.utils.config import load_settings


def build_table_records(pdf_path: str | Path, llm_client: Any | None = None) -> list[dict]:
    parser = TableParser()
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    tables = parser.extract_tables(pdf_path)
    if not tables:
        return []
    vectors = client.embed_texts([table["markdown"] for table in tables])
    records: list[dict] = []
    for index, (table, vector) in enumerate(zip(tables, vectors, strict=False), start=1):
        records.append(
            {
                "id": index,
                "chunk_id": f"ticket03-{index}",
                "ticket": "03",
                "page": table["page"],
                "text": table["markdown"],
                "source": table["source"],
                "vector": vector,
            }
        )
    return records


def ingest_table_records(
    collection_name: str,
    records: list[dict],
    milvus_client: MilvusStoreClient | None = None,
    drop_existing: bool = False,
) -> None:
    if not records:
        return
    client = milvus_client or MilvusStoreClient()
    client.create_collection(
        CollectionSchemaSpec(collection_name=collection_name, vector_dim=len(records[0]["vector"])),
        drop_existing=drop_existing,
    )
    client.insert(collection_name, records)


def query_tables(collection_name: str, query: str, llm_client: Any | None = None, top_k: int = 3) -> dict:
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    query_vector = client.embed_texts([query])[0]
    retriever = VectorRetriever(MilvusStoreClient())
    contexts = retriever.search(collection_name, query_vector, top_k=top_k)
    return answer_with_context(query, contexts, client)
