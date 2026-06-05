from __future__ import annotations

from pathlib import Path
from typing import Iterable

import fitz


def _fallback_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        cells = [cell.strip() for cell in line.replace("\t", " ").split("  ") if cell.strip()]
        if len(cells) >= 2:
            rows.append(cells)
    return rows


def _normalize_cell(cell: object) -> str:
    if cell is None:
        return ""
    return " ".join(str(cell).split())


def table_to_markdown(rows: Iterable[Iterable[str]]) -> str:
    materialized = [
        [_normalize_cell(cell) for cell in row]
        for row in rows
        if row and any(_normalize_cell(cell) for cell in row)
    ]
    if not materialized:
        return ""
    width = max(len(row) for row in materialized)
    normalized = [row + [""] * (width - len(row)) for row in materialized]
    header = normalized[0]
    separator = ["---"] * width
    body = normalized[1:] or [[""] * width]
    markdown_rows = [header, separator, *body]
    return "\n".join("| " + " | ".join(row) + " |" for row in markdown_rows)


class TableParser:
    def extract_tables(self, pdf_path: str | Path) -> list[dict]:
        path = Path(pdf_path)
        document = fitz.open(path)
        tables: list[dict] = []
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            found_tables = []
            try:
                finder = page.find_tables()
                found_tables = [table.extract() for table in finder.tables]
            except Exception:
                found_tables = []
            if not found_tables:
                lines = [line.strip() for line in page.get_text("text").splitlines() if line.strip()]
                fallback_rows = _fallback_table(lines)
                if fallback_rows:
                    found_tables = [fallback_rows]
            for table_index, rows in enumerate(found_tables, start=1):
                markdown = table_to_markdown(rows)
                if markdown:
                    tables.append(
                        {
                            "page": page_index + 1,
                            "table_index": table_index,
                            "rows": rows,
                            "markdown": markdown,
                            "source": f"{path.name}#page={page_index + 1}&table={table_index}",
                        }
                    )
        return tables
