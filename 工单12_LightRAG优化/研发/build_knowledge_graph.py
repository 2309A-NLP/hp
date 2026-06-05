from __future__ import annotations

# 工单12: 构建 LightRAG 轻量图结构

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import dump_json


def extract_entities_and_relations(text: str) -> dict:
    sentences = [sentence.strip() for sentence in re.split(r"[。！？!?\n]", text) if sentence.strip()]
    entities = []
    relations = []
    for sentence_index, sentence in enumerate(sentences, start=1):
        tokens = [token for token in re.split(r"[\s,，;；:：]", sentence) if token]
        if len(tokens) >= 2:
            head = tokens[0]
            tail = tokens[-1]
            entities.extend([{"name": head}, {"name": tail}])
            relations.append({"subject": head, "predicate": "related_to", "object": tail, "sentence_index": sentence_index})
    dedup_entities = {item["name"]: item for item in entities}
    return {"entities": list(dedup_entities.values()), "relations": relations}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--document", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    text = Path(args.document).read_text(encoding="utf-8-sig")
    graph = extract_entities_and_relations(text)
    dump_json(args.output, graph)
    print(f"entities={len(graph['entities'])} relations={len(graph['relations'])}")


if __name__ == "__main__":
    main()
