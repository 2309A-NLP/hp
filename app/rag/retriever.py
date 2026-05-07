from typing import Dict, List, Optional

from pymilvus import Collection, connections, utility, DataType

from app.core.config import settings
from app.rag import embedder


_COLLECTION_NAME = "rag_chunks"


def _connect():
    connections.connect(
        alias="default",
        host=settings.MILVUS_HOST,
        port=settings.MILVUS_PORT
    )


def _embed_query(query: str):
    """
    适配当前项目的 app/rag/embedder.py。

    当前 embedder.py 结构大概率是：
        embedder = Embedder()
        embedder.encode(...)
    """

    if hasattr(embedder, "embedder") and hasattr(embedder.embedder, "encode"):
        vector = embedder.embedder.encode([query])[0]
        return vector.tolist() if hasattr(vector, "tolist") else vector

    if hasattr(embedder, "embed_texts"):
        return embedder.embed_texts([query])[0]

    if hasattr(embedder, "embed_text"):
        return embedder.embed_text(query)

    if hasattr(embedder, "get_embedding"):
        return embedder.get_embedding(query)

    if hasattr(embedder, "get_embeddings"):
        return embedder.get_embeddings([query])[0]

    if hasattr(embedder, "embed"):
        result = embedder.embed([query])
        if isinstance(result, list) and result and isinstance(result[0], list):
            return result[0]
        return result

    raise RuntimeError("未找到可用的 embedding 方法，请检查 app/rag/embedder.py")


def _get_vector_field_name(collection: Collection) -> str:
    """
    自动识别 Milvus collection 里的向量字段名。

    之前写死 anns_field='embedding' 会报错：
        fieldName(embedding) not found

    所以这里从 schema 里找 FLOAT_VECTOR 字段。
    """

    vector_types = {
        DataType.FLOAT_VECTOR,
        DataType.BINARY_VECTOR,
        DataType.FLOAT16_VECTOR,
        DataType.BFLOAT16_VECTOR,
        DataType.SPARSE_FLOAT_VECTOR,
    }

    for field in collection.schema.fields:
        if field.dtype in vector_types:
            return field.name

    field_names = [field.name for field in collection.schema.fields]

    raise RuntimeError(
        f"没有在 Milvus collection 中找到向量字段。当前字段有：{field_names}"
    )


def _escape_expr_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _build_expr(kb_id: Optional[str] = None) -> Optional[str]:
    if kb_id:
        safe_kb_id = _escape_expr_value(kb_id)
        return f'kb_id == "{safe_kb_id}"'

    return None


def _hit_to_item(hit) -> Dict:
    entity = hit.entity

    return {
        "text": entity.get("text"),
        "file_name": entity.get("file_name"),
        "page_num": entity.get("page_num"),
        "kb_id": entity.get("kb_id"),
        "score": round(float(hit.score), 4)
    }


def _expand_query_keywords(query: str) -> List[str]:
    """
    关键词扩展。

    解决：
    “什么是个人信息？”这种短问题，向量检索可能搜不到第四条定义。
    """

    if not query:
        return []

    keywords = []

    important_terms = [
        "个人信息",
        "敏感个人信息",
        "处理个人信息",
        "个人信息处理者",
        "同意",
        "撤回同意",
        "公开",
        "删除",
        "更正",
        "查阅",
        "复制",
        "转移",
        "原则",
        "合法",
        "正当",
        "必要",
        "诚信",
        "告知",
        "处理目的",
        "保存期限",
        "安全措施",
        "高血压",
        "咖啡",
        "血压",
        "降压药"
    ]

    for term in important_terms:
        if term in query:
            keywords.append(term)

    is_definition_question = (
        "什么是" in query
        or "是什么" in query
        or "定义" in query
        or "含义" in query
        or "概念" in query
    )

    if "个人信息" in query and is_definition_question:
        keywords.extend([
            "第四条",
            "个人信息是以电子",
            "以电子或者其他方式记录",
            "已识别",
            "可识别",
            "自然人有关的各种信息",
            "不包括匿名化处理"
        ])

    if "个人信息" in query and "原则" in query:
        keywords.extend([
            "合法",
            "正当",
            "必要",
            "诚信",
            "公开",
            "透明",
            "目的明确",
            "最小必要"
        ])

    unique_keywords = []

    for keyword in keywords:
        if keyword and keyword not in unique_keywords:
            unique_keywords.append(keyword)

    return unique_keywords


def _query_rows(
    collection: Collection,
    kb_id: Optional[str] = None,
    limit: int = 10000
) -> List[Dict]:
    """
    从 Milvus 中取出 chunk 文本，供关键词兜底检索使用。
    """

    expr = _build_expr(kb_id)

    if expr:
        return collection.query(
            expr=expr,
            output_fields=["text", "file_name", "page_num", "kb_id"],
            limit=limit
        )

    return collection.query(
        expr='kb_id != ""',
        output_fields=["text", "file_name", "page_num", "kb_id"],
        limit=limit
    )


def _build_page_context(rows: List[Dict], file_name: str, page_num) -> str:
    """
    拼接同一文件同一页内容。

    解决定义被切成两段的问题：
    第一段：第四条 个人信息是以电子或者其他方式记录的与已识别
    第二段：或者可识别的自然人有关的各种信息……
    """

    page_texts = []

    for row in rows:
        if row.get("file_name") == file_name and row.get("page_num") == page_num:
            text = row.get("text", "") or ""

            if text and text not in page_texts:
                page_texts.append(text)

    page_context = "".join(page_texts)

    return page_context[:1200]


def _keyword_search(
    collection: Collection,
    query: str,
    kb_id: Optional[str] = None,
    limit: int = 10
) -> List[Dict]:
    """
    关键词兜底检索。

    作用：
    当向量检索搜不到“第四条 个人信息定义”时，
    直接用关键词从 chunks 里找。
    """

    keywords = _expand_query_keywords(query)

    if not keywords:
        return []

    rows = _query_rows(
        collection=collection,
        kb_id=kb_id
    )

    scored_items = []

    for row in rows:
        text = row.get("text", "") or ""

        if not text:
            continue

        score = 0

        for keyword in keywords:
            if keyword in text:
                score += max(len(keyword), 2)

        if score <= 0:
            continue

        file_name = row.get("file_name")
        page_num = row.get("page_num")

        is_definition_hit = (
            "第四条" in text
            or "个人信息是以电子" in text
            or "自然人有关的各种信息" in text
        )

        if is_definition_hit:
            final_text = _build_page_context(
                rows=rows,
                file_name=file_name,
                page_num=page_num
            )
        else:
            final_text = text

        item = {
            "text": final_text,
            "file_name": file_name,
            "page_num": page_num,
            "kb_id": row.get("kb_id"),
            "score": round(0.9 + min(score, 20) / 100, 4)
        }

        scored_items.append(item)

    scored_items.sort(key=lambda x: x.get("score", 0), reverse=True)

    return scored_items[:limit]


def _vector_search(
    collection: Collection,
    query: str,
    top_k: int = 5,
    kb_id: Optional[str] = None
) -> List[Dict]:
    """
    Milvus 向量检索。
    """

    query_vector = _embed_query(query)
    vector_field_name = _get_vector_field_name(collection)

    search_params = {
        "metric_type": "COSINE",
        "params": {
            "nprobe": 10
        }
    }

    expr = _build_expr(kb_id)

    if expr:
        results = collection.search(
            data=[query_vector],
            anns_field=vector_field_name,
            param=search_params,
            limit=top_k,
            expr=expr,
            output_fields=["text", "file_name", "page_num", "kb_id"]
        )
    else:
        results = collection.search(
            data=[query_vector],
            anns_field=vector_field_name,
            param=search_params,
            limit=top_k,
            output_fields=["text", "file_name", "page_num", "kb_id"]
        )

    items = []

    for hit in results[0]:
        items.append(_hit_to_item(hit))

    return items


def _dedupe_items(items: List[Dict]) -> List[Dict]:
    """
    去重。

    你现在同一个 PDF 上传过两次，会出现两个文件名不同但内容相同的结果。
    这里按 text 前 120 字 + 页码去重。
    """

    deduped = []
    seen = set()

    for item in items:
        text = (item.get("text") or "").strip()
        page_num = item.get("page_num")

        key = (text[:120], page_num)

        if key in seen:
            continue

        seen.add(key)
        deduped.append(item)

    return deduped


def search(
    query: str,
    top_k: int = 5,
    kb_id: Optional[str] = None
) -> List[Dict]:
    """
    统一检索入口。

    流程：
    1. 关键词兜底检索
    2. 向量检索
    3. 合并
    4. 去重
    5. 排序
    6. 返回 top_k
    """

    _connect()

    if not utility.has_collection(_COLLECTION_NAME):
        return []

    collection = Collection(_COLLECTION_NAME)
    collection.load()

    recall_limit = max(top_k * 5, 20)

    keyword_items = _keyword_search(
        collection=collection,
        query=query,
        kb_id=kb_id,
        limit=top_k * 2
    )

    vector_items = _vector_search(
        collection=collection,
        query=query,
        top_k=recall_limit,
        kb_id=kb_id
    )

    merged_items = keyword_items + vector_items
    merged_items = _dedupe_items(merged_items)

    merged_items.sort(key=lambda x: x.get("score", 0), reverse=True)

    return merged_items[:top_k]