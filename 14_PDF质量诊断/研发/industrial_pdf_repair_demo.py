from __future__ import annotations

# 工单14: 低质量工业 PDF 解析修复演示

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_clients.mock_llm import MockLLMClient
from common.parsers.low_quality_pdf_parser import LowQualityPDFParser


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--output-dir", default=str(ROOT / "tmp" / "ticket14_images"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    report = LowQualityPDFParser(llm_client=MockLLMClient()).inspect(args.pdf, args.output_dir)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
