from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CollectionSchemaSpec:
    collection_name: str
    vector_dim: int
    description: str = "Submission-style RAG collection"
