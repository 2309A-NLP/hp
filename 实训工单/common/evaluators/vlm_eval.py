from __future__ import annotations


def evaluate_vlm_rows(rows: list[dict]) -> dict:
    if not rows:
        return {"term_accuracy": 0.0, "reasoning_accuracy": 0.0}
    term_hits = 0
    reasoning_hits = 0
    for row in rows:
        expected_terms = set(row.get("expected_terms", []))
        predicted_terms = set(row.get("predicted_terms", []))
        term_hits += 1 if expected_terms.issubset(predicted_terms) else 0
        reasoning_hits += 1 if row.get("expected_answer") == row.get("predicted_answer") else 0
    count = len(rows)
    return {
        "term_accuracy": round(term_hits / count, 4),
        "reasoning_accuracy": round(reasoning_hits / count, 4),
    }
