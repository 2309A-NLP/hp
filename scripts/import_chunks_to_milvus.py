import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.core.config import settings
from app.rag.embedder import embedder

COLLECTION_NAME = "rag_chunks"

def create_collection():
    # 检查表是否存在
    if utility.has_collection(COLLECTION_NAME):
        Collection(COLLECTION_NAME).drop()
        print(f"⚠️ 已删除旧的 {COLLECTION_NAME} 表")

    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="chunk_id", dtype=DataType.INT64),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name="file_name", dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name="page_num", dtype=DataType.INT64),
        FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=768),
    ]
    
    schema = CollectionSchema(fields=fields, description="RAG 知识卡片")
    collection = Collection(name=COLLECTION_NAME, schema=schema)
    
    index_params = {
        "metric_type": "COSINE",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 128}
    }
    collection.create_index(field_name="vector", index_params=index_params)
    print(f"✅ 新表 {COLLECTION_NAME} 已创建，并建立索引")
    return collection

def import_chunks(json_path: str):
    connections.connect(host=settings.MILVUS_HOST, port=settings.MILVUS_PORT)
    print(f"✅ 已连接 Milvus ({settings.MILVUS_HOST}:{settings.MILVUS_PORT})")
    
    collection = create_collection()
    
    with open(json_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    print(f"📄 共读取 {len(chunks)} 张卡片")
    
    texts = [chunk["text"][:2000] for chunk in chunks]
    print("🧠 正在向量化...")
    vectors = embedder.encode(texts)
    print("✅ 向量化完成")
    
    data = [
        [chunk["chunk_id"] for chunk in chunks],
        [chunk["text"][:2000] for chunk in chunks],
        [chunk["file_name"] for chunk in chunks],
        [chunk["page_num"] for chunk in chunks],
        vectors.tolist()
    ]
    
    collection.insert(data)
    collection.flush()
    print("✅ 数据已插入，正在构建索引...")
    collection.load()
    print(f"🎉 入库完成！档案室现有 {collection.num_entities} 张卡片")

if __name__ == "__main__":
    chunks_file = "data/processed/中华人民共和国个人信息保护法_chunks.json"
    if not os.path.exists(chunks_file):
        # 尝试寻找任意 _chunks.json
        processed = "data/processed"
        files = [f for f in os.listdir(processed) if f.endswith("_chunks.json")]
        if files:
            chunks_file = os.path.join(processed, files[0])
        else:
            print(f"❌ 找不到任何 _chunks.json 文件")
            sys.exit(1)
    import_chunks(chunks_file)