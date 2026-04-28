from pymilvus import Collection, CollectionSchema, FieldSchema, DataType, connections
from app.core.config import settings

COLLECTION_NAME = "rag_chunks"

def _connect():
    """连接 Milvus"""
    connections.connect(host=settings.MILVUS_HOST, port=settings.MILVUS_PORT)

def _ensure_collection():
    """
    确保表存在且字段匹配。
    如果字段数不对，就删掉重建。
    """
    from pymilvus import utility
    _connect()
    
    # 新表的字段定义（7 个字段）
    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="chunk_id", dtype=DataType.INT64),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name="file_name", dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name="page_num", dtype=DataType.INT64),
        FieldSchema(name="kb_id", dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name="doc_id", dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=768),
    ]
    
    # 如果表已存在，检查字段是否匹配
    if utility.has_collection(COLLECTION_NAME):
        col = Collection(COLLECTION_NAME)
        existing_fields = col.schema.fields
        if len(existing_fields) == len(fields):
            return col  # 字段匹配，直接返回
        else:
            print(f"⚠️ 表字段数不匹配 (旧: {len(existing_fields)}, 新: {len(fields)})，删掉重建...")
            col.drop()
    
    # 创建新表
    schema = CollectionSchema(fields=fields, description="RAG 知识卡片")
    col = Collection(name=COLLECTION_NAME, schema=schema)
    
    index_params = {
        "metric_type": "COSINE",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 128}
    }
    col.create_index(field_name="vector", index_params=index_params)
    col.load()
    print(f"✅ 新表 {COLLECTION_NAME} 已创建，字段数: {len(fields)}")
    return col

def insert_to_milvus(chunks, vectors, doc_id):
    """将分块向量批量插入 Milvus"""
    col = _ensure_collection()
    col.load()
    
    data = [
        [c["chunk_id"] for c in chunks],
        [c["text"][:2000] for c in chunks],
        [c.get("file_name", "") for c in chunks],
        [c.get("page_num", 1) for c in chunks],
        [c.get("kb_id", "") for c in chunks],
        [doc_id for _ in chunks],
        vectors.tolist()
    ]
    
    col.insert(data)
    col.flush()
    print(f"✅ 已插入 {len(chunks)} 条向量到 Milvus，doc_id={doc_id}")

def delete_from_milvus(doc_id: str):
    """根据 doc_id 删除 Milvus 中的向量"""
    from pymilvus import utility
    _connect()
    
    if not utility.has_collection(COLLECTION_NAME):
        print(f"⚠️ 表 {COLLECTION_NAME} 不存在，跳过删除")
        return
    
    col = Collection(COLLECTION_NAME)
    col.load()
    expr = f'doc_id == "{doc_id}"'
    col.delete(expr)
    col.flush()
    print(f"✅ 已从 Milvus 删除 doc_id={doc_id} 的向量")