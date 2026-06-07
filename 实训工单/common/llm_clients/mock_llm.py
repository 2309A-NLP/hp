from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from pathlib import Path


def _tokenize(text: str) -> list[str]:
    ascii_tokens = re.findall(r"[A-Za-z0-9_]+", text.lower())
    han_text = "".join(char for char in text if "\u4e00" <= char <= "\u9fff")
    han_tokens = [han_text[index : index + 2] for index in range(max(0, len(han_text) - 1))]
    return ascii_tokens + han_tokens


def _hash_vector(text: str, dim: int = 256) -> list[float]:
    vector = [0.0] * dim
    tokens = _tokenize(text)
    if not tokens:
        tokens = [text.strip() or "empty"]
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        weight = 1.0 + (digest[5] / 255.0)
        vector[bucket] += sign * weight
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [round(value / norm, 6) for value in vector]


@dataclass(slots=True)
class MockLLMClient:
    vector_dim: int = 256

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [_hash_vector(text, self.vector_dim) for text in texts]

    def complete(self, prompt: str) -> str:
        preview = prompt.strip().splitlines()[:4]
        return "Mock answer based on prompt:\n" + "\n".join(preview)

    def describe_image(self, image_path: str, ocr_text: str = "") -> str:
        suffix = f" OCR={ocr_text[:80]}" if ocr_text else ""
        return f"Image description generated from {Path(image_path).name}.{suffix}"
