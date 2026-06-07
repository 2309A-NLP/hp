from __future__ import annotations

from common.evaluators.retrieval_metrics import summarize_queries


def compare_runs(baseline_rows: list[dict], candidate_rows: list[dict]) -> dict:
    baseline = summarize_queries(baseline_rows)
    candidate = summarize_queries(candidate_rows)
    delta = {metric: round(candidate[metric] - baseline[metric], 4) for metric in baseline}
    return {"baseline": baseline, "candidate": candidate, "delta": delta}
