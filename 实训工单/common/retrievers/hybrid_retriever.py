from __future__ import annotations


def reciprocal_rank_fusion(result_sets: list[list[dict]], top_k: int = 5) -> list[dict]:
    merged: dict[str, dict] = {}
    for result_set in result_sets:
        for rank, item in enumerate(result_set, start=1):
            key = item.get("id") or item.get("chunk_id") or item.get("source") or str(rank)
            score = 1.0 / (60 + rank)
            if key not in merged:
                merged[key] = {**item, "rrf_score": 0.0}
            merged[key]["rrf_score"] += score
    return sorted(merged.values(), key=lambda item: item["rrf_score"], reverse=True)[:top_k]
