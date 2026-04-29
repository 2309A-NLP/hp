from pymilvus import Collection, connections
from app.core.config import settings
from app.rag.embedder import embedder

_COLLECTION_NAME = "rag_chunks"


def _connect():
    connections.connect(
        alias="default",
        host=settings.MILVUS_HOST,
        port=settings.MILVUS_PORT
    )


def search(query: str, top_k: int = 5, kb_id: str = None):
    _connect()

    collection = Collection(_COLLECTION_NAME)
    collection.load()

    query_vec = embedder.encode([query])

    search_params = {
        "metric_type": "COSINE",
        "params": {"nprobe": 10}
    }

    expr = None
    if kb_id:
        expr = f'kb_id == "{kb_id}"'

    results = collection.search(
        data=query_vec,
        anns_field="vector",
        param=search_params,
        limit=top_k,
        expr=expr,
        output_fields=["text", "file_name", "page_num", "kb_id"]
    )

    hits = []

    for hits_list in results:
        for hit in hits_list:
            hits.append({
                "text": hit.entity.get("text"),
                "file_name": hit.entity.get("file_name"),
                "page_num": hit.entity.get("page_num"),
                "kb_id": hit.entity.get("kb_id"),
                "score": round(hit.score, 4)
            })

    return hits