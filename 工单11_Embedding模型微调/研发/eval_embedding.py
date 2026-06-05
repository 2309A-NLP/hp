from __future__ import annotations

# 工单11: Embedding 评估与对比

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.evaluators.embedding_eval import compare_runs
from common.utils.file_utils import dump_json, load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True, help="baseline JSONL，字段: relevant_ids, predicted_ids")
    parser.add_argument("--candidate", required=True, help="candidate JSONL，字段: relevant_ids, predicted_ids")
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    baseline_rows = load_jsonl(args.baseline)
    candidate_rows = load_jsonl(args.candidate)
    report = compare_runs(baseline_rows, candidate_rows)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        dump_json(args.output, report)


if __name__ == "__main__":
    main()
