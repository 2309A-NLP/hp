from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

from common.utils.config import load_settings


@dataclass(slots=True)
class OpenAICompatibleClient:
    api_base: str | None = None
    api_key: str | None = None
    chat_model: str | None = None
    embedding_model: str | None = None
    timeout_seconds: int | None = None

    def __post_init__(self) -> None:
        settings = load_settings()
        self.api_base = self.api_base or settings.openai_api_base
        self.api_key = self.api_key or settings.openai_api_key
        self.chat_model = self.chat_model or settings.chat_model
        self.embedding_model = self.embedding_model or settings.embedding_model
        self.timeout_seconds = self.timeout_seconds or settings.timeout_seconds

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            f"{self.api_base.rstrip('/')}/{path.lstrip('/')}",
            headers=self.headers,
            json=payload,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        payload = {"model": self.embedding_model, "input": texts}
        data = self._post("/embeddings", payload)
        return [item["embedding"] for item in data["data"]]

    def complete(self, prompt: str) -> str:
        payload = {
            "model": self.chat_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }
        data = self._post("/chat/completions", payload)
        return data["choices"][0]["message"]["content"]

    def describe_image(self, image_path: str, ocr_text: str = "") -> str:
        prompt = f"请基于图片路径 `{image_path}` 和 OCR 文本 `{ocr_text}` 生成 1 段简要描述。"
        return self.complete(prompt)
