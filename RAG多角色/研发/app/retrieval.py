"""
BM25 + RRF Hybrid Retrieval 模块
简单实现：BM25 关键词检索 + 向量检索 + RRF 融合。
"""

import math
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np


@dataclass
class BM25Result:
    text: str
    score: float
    index: int  # 在原始 chunks 列表中的位置


class SimpleBM25:
    """简单 BM25 实现，字符级分词"""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.chunks: List[str] = []
        self.doc_freq: Dict[str, int] = {}
        self.avg_doc_len: float = 0.0
        self.doc_lengths: List[int] = []
        self.n_docs: int = 0

    def build_index(self, chunks: List[str]):
        self.chunks = chunks
        self.n_docs = len(chunks)
        self.doc_freq = Counter()
        self.doc_lengths = []

        for chunk in chunks:
            tokens = self._tokenize(chunk)
            self.doc_lengths.append(len(tokens))
            for token in set(tokens):
                self.doc_freq[token] += 1

        self.avg_doc_len = sum(self.doc_lengths) / self.n_docs if self.n_docs > 0 else 0

    def search(self, query: str, top_k: int = 5) -> List[BM25Result]:
        if self.n_docs == 0:
            return []

        query_tokens = self._tokenize(query)
        scores = []

        for i, chunk in enumerate(self.chunks):
            doc_tokens = self._tokenize(chunk)
            score = self._score(query_tokens, doc_tokens, i)
            if score > 0:
                scores.append(BM25Result(text=chunk, score=score, index=i))

        scores.sort(key=lambda x: x.score, reverse=True)
        return scores[:top_k]

    def _tokenize(self, text: str) -> List[str]:
        """字符级分词（中文友好）"""
        return list(text.replace(" ", "").replace("\n", ""))

    def _score(self, query_tokens: List[str], doc_tokens: List[str], doc_idx: int) -> float:
        doc_len = self.doc_lengths[doc_idx]
        tf = Counter(doc_tokens)
        score = 0.0

        for token in query_tokens:
            if token not in self.doc_freq:
                continue
            df = self.doc_freq[token]
            idf = math.log((self.n_docs - df + 0.5) / (df + 0.5) + 1)
            term_tf = tf.get(token, 0)
            numerator = term_tf * (self.k1 + 1)
            denominator = term_tf + self.k1 * (1 - self.b + self.b * doc_len / self.avg_doc_len)
            score += idf * numerator / denominator

        return score


def rrf_fusion(
    vector_results: List[Tuple[str, float, int]],
    bm25_results: List[BM25Result],
    k: int = 60,
    top_k: int = 5,
) -> List[Tuple[str, float, int]]:
    """
    Reciprocal Rank Fusion (RRF)。
    输入：向量检索结果 [(text, score, index), ...] 和 BM25 结果。
    输出：融合后的 [(text, rrf_score, index), ...]。
    """
    scores: Dict[int, float] = {}
    text_map: Dict[int, str] = {}

    for rank, (text, _, idx) in enumerate(vector_results):
        scores[idx] = scores.get(idx, 0) + 1.0 / (k + rank + 1)
        text_map[idx] = text

    for rank, r in enumerate(bm25_results):
        scores[r.index] = scores.get(r.index, 0) + 1.0 / (k + rank + 1)
        text_map[r.index] = r.text

    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
    return [(text_map[idx], score, idx) for idx, score in sorted_items]
