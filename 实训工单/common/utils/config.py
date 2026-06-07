from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(slots=True)
class Settings:
    milvus_uri: str = os.getenv("MILVUS_URI", "http://127.0.0.1:19530")
    milvus_token: str = os.getenv("MILVUS_TOKEN", "")
    openai_api_base: str = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
    embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    timeout_seconds: int = int(os.getenv("RAG_TIMEOUT_SECONDS", "60"))
    vector_dim: int = int(os.getenv("VECTOR_DIM", "256"))


def load_settings() -> Settings:
    return Settings()
