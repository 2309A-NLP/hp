from __future__ import annotations


def default_index_params() -> dict:
    return {
        "metric_type": "COSINE",
        "index_type": "HNSW",
        "params": {"M": 16, "efConstruction": 200},
    }
