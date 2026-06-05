from __future__ import annotations

# 工单12: LightRAG 增量更新演示

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import dump_json, load_json
from 工单12_LightRAG优化.研发.build_knowledge_graph import extract_entities_and_relations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", default="")
    parser.add_argument("--new-text", default="新增设备 模块 升级 完成。")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    graph = load_json(args.graph, default={"entities": [], "relations": []}) if args.graph else {"entities": [], "relations": []}
    increment = extract_entities_and_relations(args.new_text)
    merged_entities = {item["name"]: item for item in graph["entities"]}
    for item in increment["entities"]:
        merged_entities[item["name"]] = item
    merged = {"entities": list(merged_entities.values()), "relations": graph["relations"] + increment["relations"]}
    print(json.dumps(merged, ensure_ascii=False, indent=2))
    if args.graph and not args.dry_run:
        dump_json(args.graph, merged)


if __name__ == "__main__":
    main()
