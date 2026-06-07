from __future__ import annotations

import math


def recall_at_k(relevant_ids: set[str], retrieved_ids: list[str], k: int) -> float:
    if not relevant_ids:
        return 0.0
    return len(relevant_ids.intersection(retrieved_ids[:k])) / len(relevant_ids)


def hit_rate(relevant_ids: set[str], retrieved_ids: list[str], k: int) -> float:
    return 1.0 if relevant_ids.intersection(retrieved_ids[:k]) else 0.0


def reciprocal_rank(relevant_ids: set[str], retrieved_ids: list[str]) -> float:
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(relevant_ids: set[str], retrieved_ids: list[str], k: int) -> float:
    dcg = 0.0
    for index, doc_id in enumerate(retrieved_ids[:k], start=1):
        rel = 1.0 if doc_id in relevant_ids else 0.0
        dcg += rel / math.log2(index + 1)
    ideal_hits = min(len(relevant_ids), k)
    idcg = sum(1.0 / math.log2(index + 1) for index in range(1, ideal_hits + 1))
    return dcg / idcg if idcg else 0.0


def summarize_queries(rows: list[dict]) -> dict:
    if not rows:
        return {"Recall@1": 0.0, "Recall@3": 0.0, "Recall@5": 0.0, "MRR": 0.0, "nDCG@5": 0.0, "Hit Rate": 0.0}
    metrics = {"Recall@1": 0.0, "Recall@3": 0.0, "Recall@5": 0.0, "MRR": 0.0, "nDCG@5": 0.0, "Hit Rate": 0.0}
    for row in rows:
        relevant = set(row["relevant_ids"])
        predicted = row["predicted_ids"]
        metrics["Recall@1"] += recall_at_k(relevant, predicted, 1)
        metrics["Recall@3"] += recall_at_k(relevant, predicted, 3)
        metrics["Recall@5"] += recall_at_k(relevant, predicted, 5)
        metrics["MRR"] += reciprocal_rank(relevant, predicted)
        metrics["nDCG@5"] += ndcg_at_k(relevant, predicted, 5)
        metrics["Hit Rate"] += hit_rate(relevant, predicted, 5)
    count = len(rows)
    return {key: round(value / count, 4) for key, value in metrics.items()}
