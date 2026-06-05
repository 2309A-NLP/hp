from __future__ import annotations

from pathlib import Path
from typing import Any

import fitz

from common.utils.file_utils import ensure_dir


class ImageOCRParser:
    def __init__(self, llm_client: Any | None = None) -> None:
        self.llm_client = llm_client

    def extract_images(self, pdf_path: str | Path, output_dir: str | Path) -> list[dict]:
        path = Path(pdf_path)
        target_dir = ensure_dir(output_dir)
        document = fitz.open(path)
        results: list[dict] = []
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            for image_index, image in enumerate(page.get_images(full=True), start=1):
                xref = image[0]
                base_image = document.extract_image(xref)
                extension = base_image.get("ext", "png")
                image_path = target_dir / f"{path.stem}_p{page_index + 1}_{image_index}.{extension}"
                image_path.write_bytes(base_image["image"])
                ocr_text = ""
                description = ""
                if self.llm_client:
                    description = self.llm_client.describe_image(str(image_path), ocr_text=ocr_text)
                results.append(
                    {
                        "page": page_index + 1,
                        "image_index": image_index,
                        "image_path": str(image_path),
                        "ocr_text": ocr_text,
                        "description": description or f"Image extracted from page {page_index + 1}",
                        "source": f"{path.name}#page={page_index + 1}&image={image_index}",
                    }
                )
        return results
