"""
文档加载与文本切分
支持 PDF / TXT / MD，提取文本后按固定大小切块。
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Chunk:
    text: str
    metadata: dict  # {"source": filename, "page": N, "chunk_index": N}


def load_text_file(path: str) -> str:
    """读取纯文本文件（.txt / .md）"""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_pdf(path: str) -> str:
    """读取 PDF，使用 PyMuPDF"""
    import fitz

    doc = fitz.open(path)
    pages = []
    for i, page in enumerate(doc):
        pages.append(page.get_text())
    doc.close()
    return "\n".join(pages)


def load_pdf_pages(path: str) -> List[tuple]:
    """读取 PDF，返回 [(page_num, text), ...]"""
    import fitz

    doc = fitz.open(path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append((i + 1, text))
    doc.close()
    return pages


def load_document(path: str) -> str:
    """根据扩展名自动加载文档"""
    lower = path.lower()
    if lower.endswith(".pdf"):
        return load_pdf(path)
    elif lower.endswith((".txt", ".md")):
        return load_text_file(path)
    else:
        # 尝试当文本读
        return load_text_file(path)


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
    source: str = "",
) -> List[Chunk]:
    """
    将文本按固定大小切块，带重叠。
    返回 Chunk 列表，每个 Chunk 携带来源元数据。
    """
    chunks: List[Chunk] = []
    start = 0
    idx = 0
    while start < len(text):
        end = start + chunk_size
        piece = text[start:end].strip()
        if piece:
            chunks.append(
                Chunk(
                    text=piece,
                    metadata={"source": source, "chunk_index": idx},
                )
            )
            idx += 1
        start += chunk_size - overlap
    return chunks


def chunk_document(path: str, chunk_size: int = 500, overlap: int = 100) -> List[Chunk]:
    """加载文档并切块"""
    import os

    filename = os.path.basename(path)
    text = load_document(path)
    return chunk_text(text, chunk_size=chunk_size, overlap=overlap, source=filename)
