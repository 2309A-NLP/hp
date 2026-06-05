"""
测试：向量检索 + BM25 + RRF + Reranker + 文档切分
"""

import sys
import os
import pytest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.embedding import MockEmbedder
from app.vector_store import FAISSVectorStore


class TestVectorRetrieval:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.embedder = MockEmbedder(dim=64)
        self.store = FAISSVectorStore(dim=64)

    def test_add_and_count(self):
        texts = ["hello world", "test document"]
        embs = self.embedder.encode(texts)
        count = self.store.add(texts, embs, kb_id="kb1")
        assert count == 2
        assert self.store.count() == 2

    def test_search_returns_results(self):
        texts = ["Python 编程入门", "机器学习基础", "深度学习实战"]
        self.store.add(texts, self.embedder.encode(texts), kb_id="kb1")
        results = self.store.search(self.embedder.encode("Python"), kb_id="kb1", top_k=3)
        assert len(results) > 0
        assert all(r.score > 0 for r in results)

    def test_search_top_k_limit(self):
        texts = [f"doc_{i}" for i in range(20)]
        self.store.add(texts, self.embedder.encode(texts), kb_id="kb1")
        results = self.store.search(self.embedder.encode("doc"), kb_id="kb1", top_k=3)
        assert len(results) <= 3

    def test_search_empty_store(self):
        results = self.store.search(self.embedder.encode("test"), kb_id="kb1", top_k=5)
        assert results == []

    def test_metadata_preserved(self):
        texts = ["chunk A", "chunk B"]
        metas = [{"source": "a.pdf"}, {"source": "b.pdf"}]
        self.store.add(texts, self.embedder.encode(texts), kb_id="kb1", metadatas=metas)
        results = self.store.search(self.embedder.encode("chunk"), kb_id="kb1", top_k=2)
        assert len(results) == 2


class TestBM25:
    def test_bm25_basic(self):
        from app.retrieval import SimpleBM25

        bm25 = SimpleBM25()
        chunks = ["项目管理五大过程组", "敏捷开发 Scrum 框架", "技术方案评审要点"]
        bm25.build_index(chunks)
        results = bm25.search("项目管理", top_k=2)
        assert len(results) > 0
        assert results[0].text == "项目管理五大过程组"

    def test_bm25_empty(self):
        from app.retrieval import SimpleBM25

        bm25 = SimpleBM25()
        bm25.build_index([])
        results = bm25.search("test", top_k=5)
        assert results == []

    def test_rrf_fusion(self):
        from app.retrieval import rrf_fusion, BM25Result

        vector_results = [("doc A", 0.9, 0), ("doc B", 0.8, 1), ("doc C", 0.7, 2)]
        bm25_results = [BM25Result(text="doc B", score=5.0, index=1), BM25Result(text="doc D", score=4.0, index=3)]
        fused = rrf_fusion(vector_results, bm25_results, top_k=3)
        assert len(fused) > 0
        # doc B 出现在两个列表中，应该排名靠前
        assert fused[0][0] == "doc B"


class TestReranker:
    def test_reranker_basic(self):
        from app.reranker import rerank_by_similarity

        embedder = MockEmbedder(dim=64)
        results = [
            {"text": "Python 编程", "score": 0.5, "metadata": {}},
            {"text": "Java 开发", "score": 0.6, "metadata": {}},
        ]
        reranked = rerank_by_similarity("Python", results, embedder=embedder, top_k=2)
        assert len(reranked) == 2
        # MockEmbedder 用哈希生成向量，排序不确定，只验证返回结构正确
        assert all(hasattr(r, "text") and hasattr(r, "score") for r in reranked)
        assert reranked[0].score >= reranked[1].score

    def test_reranker_no_embedder(self):
        from app.reranker import rerank_by_similarity

        results = [
            {"text": "A", "score": 0.3, "metadata": {}},
            {"text": "B", "score": 0.9, "metadata": {}},
        ]
        reranked = rerank_by_similarity("query", results, embedder=None, top_k=2)
        assert reranked[0].text == "B"  # 按 score 降序


class TestDocumentChunking:
    def test_chunk_text_basic(self):
        from app.document import chunk_text

        text = "A" * 1000
        chunks = chunk_text(text, chunk_size=500, overlap=100)
        assert len(chunks) >= 2
        assert chunks[0].text == "A" * 500

    def test_chunk_text_metadata(self):
        from app.document import chunk_text

        text = "Hello World " * 100
        chunks = chunk_text(text, chunk_size=100, overlap=20, source="test.txt")
        assert all(c.metadata["source"] == "test.txt" for c in chunks)

    def test_chunk_text_empty(self):
        from app.document import chunk_text
        assert chunk_text("", chunk_size=500, overlap=100) == []
