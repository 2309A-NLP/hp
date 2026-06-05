from __future__ import annotations

# 工单15: 技术图纸与文本跨模态检索核心流水线

from pathlib import Path
from typing import Any

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.milvus_store.schema import CollectionSchemaSpec
from common.parsers.image_ocr_parser import ImageOCRParser
from common.parsers.pdf_text_parser import PDFTextParser
from common.retrievers.cross_modal_retriever import CrossModalRetriever
from common.retrievers.vector_retriever import VectorRetriever
from common.utils.config import load_settings
from common.utils.file_utils import ensure_dir


def build_cross_modal_records(pdf_path: str | Path, output_dir: str | Path, llm_client: Any | None = None) -> list[dict]:
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    image_items = ImageOCRParser(llm_client=client).extract_images(pdf_path, ensure_dir(output_dir))
    page_text_lookup = {
        page["page"]: " ".join(page["text"].split())[:600]
        for page in PDFTextParser().parse(pdf_path)
    }
    texts: list[str] = []
    for item in image_items:
        page_context = page_text_lookup.get(item["page"], "")
        texts.append(
            (
                f"图号待识别 页码{item['page']} 图注 {item['description']} "
                f"OCR {item['ocr_text'] or 'N/A'} PageContext {page_context}"
            ).strip()
        )
    vectors = client.embed_texts(texts)
    rows = []
    for index, (item, text, vector) in enumerate(zip(image_items, texts, vectors, strict=False), start=1):
        rows.append(
            {
                "id": index,
                "chunk_id": f"ticket15-{index}",
                "ticket": "15",
                "page": item["page"],
                "text": text,
                "source": item["source"],
                "vector": vector,
            }
        )
    return rows


def ingest_cross_modal_records(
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


def query_cross_modal(collection_name: str, query: str, llm_client: Any | None = None, top_k: int = 5) -> list[dict]:
    client = llm_client or MockLLMClient(vector_dim=load_settings().vector_dim)
    query_vector = client.embed_texts([query])[0]
    return CrossModalRetriever(VectorRetriever(MilvusStoreClient())).search(collection_name, query_vector, top_k=top_k)
