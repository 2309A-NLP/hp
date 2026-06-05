from __future__ import annotations

# 工单16: VLM 评估脚本

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.evaluators.vlm_eval import evaluate_vlm_rows
from common.utils.file_utils import load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--labels", required=True)
    args = parser.parse_args()

    predictions = {row["id"]: row for row in load_jsonl(args.predictions)}
    labels = load_jsonl(args.labels)
    rows = []
    for label in labels:
        pred = predictions.get(label["id"], {})
        rows.append(
            {
                "expected_terms": label.get("expected_terms", []),
                "predicted_terms": pred.get("predicted_terms", []),
                "expected_answer": label.get("expected_answer"),
                "predicted_answer": pred.get("predicted_answer"),
            }
        )
    report = evaluate_vlm_rows(rows)
    report["comparison_note"] = "\u5fae\u8c03\u524d\u540e\u5bf9\u6bd4\u62a5\u544a\u6a21\u677f\u5df2\u63d0\u4f9b\uff0c\u771f\u5b9e\u7ed3\u679c\u5f85\u8fd0\u884c\u540e\u8865\u5145"
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
