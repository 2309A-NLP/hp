from __future__ import annotations

from pathlib import Path

import fitz


class PDFTextParser:
    def parse(self, pdf_path: str | Path) -> list[dict]:
        path = Path(pdf_path)
        document = fitz.open(path)
        pages: list[dict] = []
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            pages.append(
                {
                    "page": page_index + 1,
                    "text": page.get_text("text").strip(),
                    "blocks": page.get_text("blocks"),
                }
            )
        return pages
