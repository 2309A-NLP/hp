"""
Embedding 模块
提供向量编码接口，支持本地 BGE 模型和 Mock（测试用）。
"""

from abc import ABC, abstractmethod
from typing import List, Union
import numpy as np


class BaseEmbedder(ABC):
    """Embedding 抽象接口"""

    @abstractmethod
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        """将文本编码为向量，返回 (n, dim) 数组"""
        ...

    @property
    @abstractmethod
    def dimension(self) -> int:
        """向量维度"""
        ...


class MockEmbedder(BaseEmbedder):
    """
    确定性 Mock Embedder：用文本哈希生成伪向量。
    适合单元测试和无模型环境。
    """

    def __init__(self, dim: int = 512):
        self._dim = dim

    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        vecs = []
        for t in texts:
            seed = hash(t) % (2**32)
            rng = np.random.RandomState(seed)
            v = rng.randn(self._dim).astype(np.float32)
            v = v / (np.linalg.norm(v) + 1e-9)
            vecs.append(v)
        return np.array(vecs, dtype=np.float32)

    @property
    def dimension(self) -> int:
        return self._dim


class BGEEmbedder(BaseEmbedder):
    """
    使用 sentence-transformers 加载 BGE 模型。
    默认 BAAI/bge-small-zh-v1.5 (512 维)。
    """

    def __init__(self, model_name: str = "BAAI/bge-small-zh-v1.5"):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)
        self._dim = self.model.get_sentence_embedding_dimension()

    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        return self.model.encode(texts, normalize_embeddings=True).astype(np.float32)

    @property
    def dimension(self) -> int:
        return self._dim


def get_embedder(use_mock: bool = True, model_name: str = "BAAI/bge-small-zh-v1.5") -> BaseEmbedder:
    """工厂函数：根据环境选择 Embedder"""
    if use_mock:
        return MockEmbedder()
    try:
        return BGEEmbedder(model_name)
    except Exception as e:
        print(f"[WARN] BGE 模型加载失败({e})，回退 MockEmbedder")
        return MockEmbedder()
