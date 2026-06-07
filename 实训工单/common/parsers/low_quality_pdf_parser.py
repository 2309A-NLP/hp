from __future__ import annotations

from pathlib import Path
from typing import Any

from common.parsers.image_ocr_parser import ImageOCRParser
from common.parsers.pdf_text_parser import PDFTextParser


class LowQualityPDFParser:
    def __init__(self, llm_client: Any | None = None) -> None:
        self.text_parser = PDFTextParser()
        self.image_parser = ImageOCRParser(llm_client=llm_client)

    def inspect(self, pdf_path: str | Path, image_output_dir: str | Path) -> dict:
        text_pages = self.text_parser.parse(pdf_path)
        images = self.image_parser.extract_images(pdf_path, image_output_dir)
        total_chars = sum(len(page["text"]) for page in text_pages)
        total_pages = max(len(text_pages), 1)
        avg_chars = total_chars / total_pages
        scan_like_pages = [page["page"] for page in text_pages if len(page["text"]) < 80]
        return {
            "total_pages": total_pages,
            "average_chars_per_page": avg_chars,
            "scan_like_pages": scan_like_pages,
            "needs_ocr_fallback": bool(scan_like_pages),
            "images": images,
            "retention_before_fix": round(avg_chars, 2),
            "retention_after_fix": "\u5f85\u8fd0\u884c\u540e\u8865\u5145",
        }
