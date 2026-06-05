from __future__ import annotations

# 工单11: 构建 triplet 数据集

import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import dump_jsonl, load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="原始 JSONL，每行包含 query、positive、negative_candidates")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    random.seed(11)
    rows = load_jsonl(args.input)
    triplets = []
    for row in rows:
        negatives = row.get("negative_candidates", [])
        if not negatives:
            continue
        triplets.append(
            {
                "query": row["query"],
                "positive": row["positive"],
                "negative": random.choice(negatives),
                "ticket": "11",
            }
        )
    dump_jsonl(args.output, triplets)
    print(f"generated_triplets={len(triplets)}")


if __name__ == "__main__":
    main()
