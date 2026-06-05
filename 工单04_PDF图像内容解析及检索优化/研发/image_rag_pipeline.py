from __future__ import annotations

# 工单04: PDF 图像内容解析及检索优化核心流水线

from pathlib import Path
from typing import Any

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.milvus_store.schema import CollectionSchemaSpec
from common.parsers.image_ocr_parser import ImageOCRParser
from common.parsers.pdf_text_parser import PDFTextParser
from common.retrievers.vector_retriever import VectorRetriever
from common.rag_core.rag_pipeline import answer_with_context
from common.utils.config import load_settings
from common.utils.file_utils import ensure_dir


def build_image_records(pdf_path: str | Path, output_dir: str | Path, llm_client: Any | None = None) -> list[dict]:
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    parser = ImageOCRParser(llm_client=client)
    images = parser.extract_images(pdf_path, ensure_dir(output_dir))
    page_text_lookup = {
        page["page"]: " ".join(page["text"].split())[:600]
        for page in PDFTextParser().parse(pdf_path)
    }
    descriptions: list[str] = []
    for item in images:
        page_context = page_text_lookup.get(item["page"], "")
        descriptions.append(
            (
                f"{item['description']}\n"
                f"OCR: {item['ocr_text'] or 'N/A'}\n"
                f"PageContext: {page_context}"
            ).strip()
        )
    vectors = client.embed_texts(descriptions) if descriptions else []
    records: list[dict] = []
    for index, (image, vector, text) in enumerate(zip(images, vectors, descriptions, strict=False), start=1):
        records.append(
            {
                "id": index,
                "chunk_id": f"ticket04-{index}",
                "ticket": "04",
                "page": image["page"],
                "text": text,
                "source": image["source"],
                "vector": vector,
                "image_path": image["image_path"],
            }
        )
    return records


def ingest_image_records(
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


def query_images(collection_name: str, query: str, llm_client: Any | None = None, top_k: int = 3) -> dict:
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    query_vector = client.embed_texts([query])[0]
    contexts = VectorRetriever(MilvusStoreClient()).search(collection_name, query_vector, top_k=top_k)
    return answer_with_context(query, contexts, client)
