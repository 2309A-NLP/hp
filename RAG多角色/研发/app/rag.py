"""
RAG 核心流水线（完整版）
整合：Query Rewrite → BM25+向量混合检索 → RRF → Reranker → Quality Gate → 防幻觉后处理 → Trace

设计要点：
- 每个角色绑定独立 kb_id，检索时强制按 kb_id 过滤
- Prompt 必须包含：角色 system prompt + 检索上下文 + 用户问题
- 返回 answer + sources
- 所有增强模块可开关，关闭时退化为简单向量检索
"""

import time
import logging
from dataclasses import dataclass, field
from typing import Dict, Generator, List, Optional

from .config import RoleConfig, get_role, ROLES
from .document import Chunk, chunk_document
from .embedding import BaseEmbedder, get_embedder
from .llm import LLMClient
from .vector_store import FAISSVectorStore, SearchResult, VectorStore
from .query_rewrite import rewrite_query
from .retrieval import SimpleBM25, rrf_fusion
from .reranker import rerank_by_similarity
from .quality_gate import run_quality_gates
from .postprocess import detect_hallucination, add_hallucination_disclaimer
from .trace import RAGTrace

logger = logging.getLogger("personarag.rag")


@dataclass
class RAGResponse:
    answer: str
    sources: List[Dict]
    role_id: str
    role_name: str
    trace: Optional[Dict] = None
    quality_warnings: List[str] = field(default_factory=list)
    hallucination_flags: List[Dict] = field(default_factory=list)
    rewritten_query: Optional[str] = None


class RAGPipeline:
    """
    多角色 RAG 流水线（完整版）。
    所有增强功能可通过参数开关。
    """

    def __init__(
        self,
        embedder: Optional[BaseEmbedder] = None,
        vector_store: Optional[VectorStore] = None,
        llm: Optional[LLMClient] = None,
        use_mock_embedder: bool = True,
        # 增强开关
        use_query_rewrite: bool = True,
        use_hybrid: bool = True,
        use_reranker: bool = True,
        use_quality_gate: bool = True,
        use_postprocess: bool = True,
    ):
        self.embedder = embedder or get_embedder(use_mock=use_mock_embedder)
        self.vector_store = vector_store or FAISSVectorStore(dim=self.embedder.dimension)
        self.llm = llm

        # 增强开关
        self.use_query_rewrite = use_query_rewrite
        self.use_hybrid = use_hybrid
        self.use_reranker = use_reranker
        self.use_quality_gate = use_quality_gate
        self.use_postprocess = use_postprocess

        # BM25 索引：按 kb_id 维护
        self._bm25_indexes: Dict[str, SimpleBM25] = {}
        self._kb_chunks: Dict[str, List[str]] = {}  # kb_id → [text, ...]

    # ── 文档管理 ──────────────────────────────────────────

    def ingest_document(self, path: str, kb_id: str, chunk_size: int = 500, overlap: int = 100) -> int:
        chunks = chunk_document(path, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            return 0
        texts = [c.text for c in chunks]
        metadatas = [c.metadata for c in chunks]
        embeddings = self.embedder.encode(texts)
        count = self.vector_store.add(texts, embeddings, kb_id=kb_id, metadatas=metadatas)
        self._rebuild_bm25(kb_id)
        return count

    def ingest_text(self, text: str, kb_id: str, source: str = "manual") -> int:
        from .document import chunk_text

        chunks = chunk_text(text, source=source)
        if not chunks:
            return 0
        texts = [c.text for c in chunks]
        metadatas = [c.metadata for c in chunks]
        embeddings = self.embedder.encode(texts)
        count = self.vector_store.add(texts, embeddings, kb_id=kb_id, metadatas=metadatas)
        self._rebuild_bm25(kb_id)
        return count

    def _rebuild_bm25(self, kb_id: str):
        """重建指定 kb_id 的 BM25 索引"""
        if not self.use_hybrid:
            return
        # 从 vector_store 获取该 kb_id 的所有文本
        texts = self._get_texts_by_kb(kb_id)
        self._kb_chunks[kb_id] = texts
        bm25 = SimpleBM25()
        bm25.build_index(texts)
        self._bm25_indexes[kb_id] = bm25

    def _get_texts_by_kb(self, kb_id: str) -> List[str]:
        """从 vector_store 中提取指定 kb_id 的所有文本"""
        store = self.vector_store
        if hasattr(store, '_texts') and hasattr(store, '_kb_ids'):
            return [t for t, k in zip(store._texts, store._kb_ids) if k == kb_id]
        return []

    # ── 检索 ──────────────────────────────────────────────

    def retrieve(self, query: str, kb_id: str, top_k: int = 5, trace: Optional[RAGTrace] = None) -> List[SearchResult]:
        """完整检索流程：Query Rewrite → 向量检索 → BM25 → RRF → Reranker"""

        # 1. Query Rewrite
        original_query = query
        if self.use_query_rewrite and self.llm:
            t0 = time.time()
            query = rewrite_query(query, llm=self.llm, role_context=get_role(kb_id.replace("kb_", "")).name if kb_id.replace("kb_", "") in ROLES else "")
            dur = (time.time() - t0) * 1000
            logger.debug(f"  [1/4] Query Rewrite: {dur:.0f}ms  '{original_query[:40]}' → '{query[:40]}'")
            if trace:
                trace.add_step("query_rewrite", dur, original_query, query)

        # 2. 向量检索
        t0 = time.time()
        query_emb = self.embedder.encode(query)
        vector_results = self.vector_store.search(query_emb, kb_id=kb_id, top_k=top_k * 3)
        dur = (time.time() - t0) * 1000
        logger.debug(f"  [2/4] Vector Search: {dur:.0f}ms  → {len(vector_results)} results from {kb_id}")
        if trace:
            trace.add_step("vector_search", dur, f"query={query[:50]}", f"{len(vector_results)} results")

        # 3. BM25 检索 + RRF 融合
        if self.use_hybrid and kb_id in self._bm25_indexes:
            t0 = time.time()
            bm25 = self._bm25_indexes[kb_id]
            bm25_results = bm25.search(query, top_k=top_k * 3)

            vector_tuples = [(r.text, r.score, i) for i, r in enumerate(vector_results)]
            bm25_mapped = []
            for br in bm25_results:
                bm25_mapped.append(br)

            fused = rrf_fusion(vector_tuples, bm25_results, top_k=top_k * 2)

            results = []
            for text, score, _ in fused:
                meta = {}
                for vr in vector_results:
                    if vr.text == text:
                        meta = vr.metadata
                        break
                results.append(SearchResult(text=text, score=score, metadata=meta))
            dur = (time.time() - t0) * 1000
            logger.debug(f"  [3/4] BM25+RRF: {dur:.0f}ms  bm25={len(bm25_results)} → fused={len(results)}")
            if trace:
                trace.add_step("bm25_rrf", dur, f"bm25={len(bm25_results)}", f"fused={len(results)}")
        else:
            results = vector_results

        # 4. Reranker
        if self.use_reranker and results:
            t0 = time.time()
            rerank_input = [{"text": r.text, "score": r.score, "metadata": r.metadata} for r in results]
            reranked = rerank_by_similarity(query, rerank_input, embedder=self.embedder, top_k=top_k)
            results = [SearchResult(text=r.text, score=r.score, metadata=r.metadata) for r in reranked]
            dur = (time.time() - t0) * 1000
            logger.debug(f"  [4/4] Reranker: {dur:.0f}ms  {len(rerank_input)} → {len(results)}")
            if trace:
                trace.add_step("reranker", dur, f"{len(rerank_input)} candidates", f"{len(results)} reranked")

        return results[:top_k]

    # ── 聊天 ──────────────────────────────────────────────

    def chat(
        self,
        question: str,
        role_id: str,
        top_k: int = 5,
        enable_trace: bool = False,
    ) -> RAGResponse:
        """完整 RAG 聊天流程，包含所有增强模块"""

        role = get_role(role_id)
        logger.info(f"[RAG] 开始: role={role.name} q={question[:50]}")
        trace = RAGTrace(question=question, role_id=role_id) if enable_trace else None
        if trace:
            trace.start()

        # 1. 检索（含 query rewrite + hybrid + reranker）
        results = self.retrieve(question, kb_id=role.kb_id, top_k=top_k, trace=trace)
        logger.info(f"[RAG] 检索完成: {len(results)} results from {role.kb_id}")
        rewritten = None
        if trace and trace.steps and trace.steps[0].name == "query_rewrite":
            rewritten = trace.steps[0].output_summary

        # 2. 构造上下文 + Prompt
        context = self._build_context(results)
        messages = self._build_messages(role, question, context)

        # 3. LLM 生成
        t0 = time.time()
        if self.llm is None:
            answer = f"[Mock] 关于「{question}」的检索结果共 {len(results)} 条，请配置 LLM 以获取真实回答。"
        else:
            answer = self.llm.chat(messages)
        llm_dur = (time.time() - t0) * 1000
        logger.info(f"[RAG] LLM 生成: {llm_dur:.0f}ms, {len(answer)}字")
        if trace:
            trace.add_step("llm_generate", llm_dur, f"{len(messages)} messages", answer[:100])

        # 4. Quality Gate
        quality_warnings = []
        if self.use_quality_gate:
            t0 = time.time()
            qg = run_quality_gates(results, answer, context)
            quality_warnings = qg.warnings
            if quality_warnings:
                logger.warning(f"[RAG] Quality Gate 警告: {quality_warnings}")
            if trace:
                trace.add_step("quality_gate", (time.time() - t0) * 1000,
                              f"{len(qg.checks)} checks",
                              f"passed={qg.overall_passed}, warnings={len(qg.warnings)}")
                trace.quality_warnings = quality_warnings

        # 5. 防幻觉后处理
        hallucination_flags = []
        if self.use_postprocess:
            t0 = time.time()
            hp = detect_hallucination(answer, context)
            hallucination_flags = [{"pattern": f.pattern, "text": f.matched_text, "severity": f.severity} for f in hp.flags]
            if hp.has_warnings:
                logger.warning(f"[RAG] 幻觉标记: {[f.matched_text for f in hp.flags if f.severity == 'warning']}")
                answer = add_hallucination_disclaimer(answer, hp.flags)
            if trace:
                trace.add_step("postprocess", (time.time() - t0) * 1000,
                              f"{len(hp.flags)} flags", f"has_warnings={hp.has_warnings}")
                trace.hallucination_flags = hallucination_flags

        if trace:
            trace.finish()
            logger.info(f"[RAG] Trace 总耗时: {trace.total_duration_ms:.0f}ms")

        sources = [
            {
                "text": r.text[:200],
                "score": round(r.score, 4),
                "source": r.metadata.get("source", "unknown"),
            }
            for r in results
        ]

        return RAGResponse(
            answer=answer,
            sources=sources,
            role_id=role.role_id,
            role_name=role.name,
            trace=trace.to_dict() if trace else None,
            quality_warnings=quality_warnings,
            hallucination_flags=hallucination_flags,
            rewritten_query=rewritten,
        )

    def chat_stream(
        self,
        question: str,
        role_id: str,
        top_k: int = 5,
    ) -> Generator[str, None, None]:
        """流式聊天（简化版，不含完整 trace）"""
        role = get_role(role_id)
        results = self.retrieve(question, kb_id=role.kb_id, top_k=top_k)
        context = self._build_context(results)
        messages = self._build_messages(role, question, context)

        if self.llm is None:
            yield f"[Mock] 关于「{question}」的检索结果共 {len(results)} 条。"
        else:
            yield from self.llm.chat_stream(messages)

    # ── 内部方法 ──────────────────────────────────────────

    @staticmethod
    def _build_context(results: List[SearchResult]) -> str:
        if not results:
            return "（未检索到相关文档）"
        parts = []
        for i, r in enumerate(results, 1):
            parts.append(f"[{i}] {r.text}")
        return "\n\n".join(parts)

    @staticmethod
    def _build_messages(role: RoleConfig, question: str, context: str) -> List[Dict]:
        user_content = (
            f"请根据以下检索到的文档内容回答问题。\n\n"
            f"## 检索到的文档\n{context[:4000]}\n\n"
            f"## 用户问题\n{question}\n\n"
            f"请基于上述文档内容回答。"
        )
        return [
            {"role": "system", "content": role.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def get_stats(self) -> Dict:
        stats = {"total_chunks": self.vector_store.count()}
        for role in ROLES.values():
            stats[f"kb_{role.role_id}"] = self.vector_store.count(kb_id=role.kb_id)
        stats["enhancements"] = {
            "query_rewrite": self.use_query_rewrite,
            "hybrid_retrieval": self.use_hybrid,
            "reranker": self.use_reranker,
            "quality_gate": self.use_quality_gate,
            "postprocess": self.use_postprocess,
        }
        return stats
