from __future__ import annotations

# 工单16: IMDR 数据转 JSONL

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import dump_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="CSV 文件，字段包含 image, question, answer")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = []
    with Path(args.input).open("r", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader, start=1):
            rows.append(
                {
                    "id": f"imdr-{index}",
                    "image": row["image"],
                    "messages": [
                        {"role": "user", "content": row["question"]},
                        {"role": "assistant", "content": row["answer"]},
                    ],
                    "ticket": "16",
                }
            )
    dump_jsonl(args.output, rows)
    print(f"converted_rows={len(rows)}")


if __name__ == "__main__":
    main()
