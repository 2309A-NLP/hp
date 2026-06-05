from __future__ import annotations

# 工单11: 微调后重新构建 Milvus 索引

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.milvus_store.milvus_client import MilvusStoreClient
from common.milvus_store.schema import CollectionSchemaSpec
from common.utils.file_utils import load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", required=True, help="JSONL，字段: id, text, source")
    parser.add_argument("--collection", required=True)
    args = parser.parse_args()

    rows = load_jsonl(args.corpus)
    llm_client = MockLLMClient()
    vectors = llm_client.embed_texts([row["text"] for row in rows])
    payload = []
    for row, vector in zip(rows, vectors, strict=False):
        payload.append({**row, "ticket": "11", "vector": vector})
    client = MilvusStoreClient()
    client.create_collection(CollectionSchemaSpec(collection_name=args.collection, vector_dim=len(vectors[0])))
    client.insert(args.collection, payload)
    print(f"reindexed_rows={len(payload)}")


if __name__ == "__main__":
    main()
