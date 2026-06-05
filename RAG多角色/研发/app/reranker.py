"""
Simple Reranker 模块
用 embedding 相似度对检索结果重排序（不需要安装 cross-encoder）。
"""

from dataclasses import dataclass
from typing import List

import numpy as np


@dataclass
class RerankResult:
    text: str
    score: float
    metadata: dict


def rerank_by_similarity(
    query: str,
    results: List[dict],  # [{"text": str, "score": float, "metadata": dict}, ...]
    embedder=None,
    top_k: int = 5,
) -> List[RerankResult]:
    """
    用 embedding 余弦相似度重排序。
    如果没有 embedder，直接按原始分数排序返回。
    """
    if not results:
        return []
    if embedder is None:
        # 无 embedder，按原始 score 降序
        sorted_r = sorted(results, key=lambda x: x.get("score", 0), reverse=True)
        return [
            RerankResult(text=r["text"], score=r.get("score", 0), metadata=r.get("metadata", {}))
            for r in sorted_r[:top_k]
        ]

    # 用 embedder 计算 query 与每个 text 的余弦相似度
    query_emb = embedder.encode(query)  # (dim,)
    if query_emb.ndim > 1:
        query_emb = query_emb.flatten()

    texts = [r["text"] for r in results]
    text_embs = embedder.encode(texts)  # (n, dim)

    # 余弦相似度
    query_norm = query_emb / (np.linalg.norm(query_emb) + 1e-9)
    text_norms = text_embs / (np.linalg.norm(text_embs, axis=1, keepdims=True) + 1e-9)
    similarities = text_norms @ query_norm  # (n,)

    scored = []
    for i, r in enumerate(results):
        scored.append(RerankResult(
            text=r["text"],
            score=float(similarities[i]),
            metadata=r.get("metadata", {}),
        ))

    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:top_k]
