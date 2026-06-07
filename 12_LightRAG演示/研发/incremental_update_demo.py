from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from build_knowledge_graph import extract_entities_and_relations
from common.utils.file_utils import dump_json, load_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", default="")
    parser.add_argument("--new-text", default="new device module upgrade completed")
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
