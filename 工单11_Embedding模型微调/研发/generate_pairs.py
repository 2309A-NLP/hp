from __future__ import annotations

# 工单11: 生成 embedding 微调 pairs 数据

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import dump_jsonl, load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="原始 JSONL，每行至少包含 query、positive、negative_candidates")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = load_jsonl(args.input)
    pairs = []
    for row in rows:
        pairs.append({"query": row["query"], "positive": row["positive"], "ticket": "11"})
    dump_jsonl(args.output, pairs)
    print(f"generated_pairs={len(pairs)}")


if __name__ == "__main__":
    main()
