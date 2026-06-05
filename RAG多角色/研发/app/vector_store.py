"""
向量存储模块
使用 FAISS 实现向量索引，支持按 kb_id 过滤以实现角色知识库隔离。

设计说明：
- 所有角色的向量存储在同一个 FAISS index 中（简化部署）
- 通过维护 chunk_id → kb_id 的映射表实现检索过滤
- 保留 VectorStore 抽象接口，便于替换为 Chroma / Milvus
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

try:
    import faiss

    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False


@dataclass
class SearchResult:
    text: str
    score: float
    metadata: dict


class VectorStore(ABC):
    """向量存储抽象接口"""

    @abstractmethod
    def add(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        kb_id: str,
        metadatas: Optional[List[dict]] = None,
    ) -> int:
        """添加文档到指定知识库，返回添加的条数"""
        ...

    @abstractmethod
    def search(
        self,
        query_embedding: np.ndarray,
        kb_id: str,
        top_k: int = 5,
    ) -> List[SearchResult]:
        """在指定知识库中检索，返回 top_k 结果"""
        ...

    @abstractmethod
    def count(self, kb_id: Optional[str] = None) -> int:
        """统计文档数，kb_id=None 返回总数"""
        ...

    @abstractmethod
    def delete_kb(self, kb_id: str) -> int:
        """删除整个知识库，返回删除的条数"""
        ...


class FAISSVectorStore(VectorStore):
    """
    FAISS 向量存储实现。
    单 index + 映射表实现 kb_id 过滤。
    """

    def __init__(self, dim: int = 512):
        if not HAS_FAISS:
            raise ImportError("请安装 faiss-cpu: pip install faiss-cpu")
        self.dim = dim
        self.index = faiss.IndexFlatL2(dim)
        # 并行数据结构：与 FAISS index 行号对齐
        self._texts: List[str] = []
        self._kb_ids: List[str] = []
        self._metadatas: List[dict] = []

    def add(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        kb_id: str,
        metadatas: Optional[List[dict]] = None,
    ) -> int:
        if len(texts) == 0:
            return 0
        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)
        assert embeddings.shape[1] == self.dim, f"维度不匹配: {embeddings.shape[1]} != {self.dim}"

        self.index.add(embeddings.astype(np.float32))
        for i, t in enumerate(texts):
            self._texts.append(t)
            self._kb_ids.append(kb_id)
            self._metadatas.append(metadatas[i] if metadatas else {})
        return len(texts)

    def search(
        self,
        query_embedding: np.ndarray,
        kb_id: str,
        top_k: int = 5,
    ) -> List[SearchResult]:
        if self.index.ntotal == 0:
            return []
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        # 检索比 top_k 更多的候选，然后过滤
        retrieve_k = min(top_k * 10, self.index.ntotal)
        distances, indices = self.index.search(query_embedding.astype(np.float32), retrieve_k)

        results: List[SearchResult] = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(self._kb_ids):
                continue
            if self._kb_ids[idx] != kb_id:
                continue
            score = 1.0 / (1.0 + float(dist))
            results.append(
                SearchResult(
                    text=self._texts[idx],
                    score=score,
                    metadata=self._metadatas[idx],
                )
            )
            if len(results) >= top_k:
                break
        return results

    def count(self, kb_id: Optional[str] = None) -> int:
        if kb_id is None:
            return self.index.ntotal
        return sum(1 for k in self._kb_ids if k == kb_id)

    def delete_kb(self, kb_id: str) -> int:
        """
        删除指定知识库的所有条目。
        实现方式：重建整个 FAISS index（适合中小规模数据）。
        """
        keep = [i for i, k in enumerate(self._kb_ids) if k != kb_id]
        removed = len(self._kb_ids) - len(keep)

        if keep:
            # 重建
            vecs = np.vstack([
                self.index.reconstruct(i) for i in keep
            ]).astype(np.float32)
            self.index = faiss.IndexFlatL2(self.dim)
            self.index.add(vecs)
            self._texts = [self._texts[i] for i in keep]
            self._kb_ids = [self._kb_ids[i] for i in keep]
            self._metadatas = [self._metadatas[i] for i in keep]
        else:
            self.index = faiss.IndexFlatL2(self.dim)
            self._texts = []
            self._kb_ids = []
            self._metadatas = []
        return removed
