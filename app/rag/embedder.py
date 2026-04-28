import numpy as np
from typing import List, Union

class Embedder:
    def __init__(self, model_name: str = "local-embedder"):
        self.dim = 768
        print(f"✅ 已启用本地免网络 Embedding（{self.dim} 维）")

    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        vectors = []
        for text in texts:
            hash_value = hash(text)
            rng = np.random.default_rng(abs(hash_value) % (2**31))
            vec = rng.standard_normal(self.dim, dtype=np.float32)
            vec = vec / np.linalg.norm(vec)
            vectors.append(vec)
        return np.array(vectors, dtype=np.float32)

# 这一行必须在最外层，顶格写
embedder = Embedder()