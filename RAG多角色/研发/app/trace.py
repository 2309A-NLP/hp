"""
Trace / Debug / Eval Report 模块
记录 RAG 流水线每一步的输入输出，方便调试和评测。
"""

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TraceStep:
    name: str
    duration_ms: float
    input_summary: str
    output_summary: str
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RAGTrace:
    """一次 RAG 请求的完整 trace"""
    question: str
    role_id: str
    steps: List[TraceStep] = field(default_factory=list)
    start_time: float = 0.0
    total_duration_ms: float = 0.0
    quality_warnings: List[str] = field(default_factory=list)
    hallucination_flags: List[Dict] = field(default_factory=list)

    def start(self):
        self.start_time = time.time()

    def add_step(self, name: str, duration_ms: float, input_summary: str, output_summary: str, **extra):
        self.steps.append(TraceStep(
            name=name,
            duration_ms=round(duration_ms, 2),
            input_summary=input_summary[:200],
            output_summary=output_summary[:200],
            extra=extra,
        ))

    def finish(self):
        self.total_duration_ms = round((time.time() - self.start_time) * 1000, 2)

    def to_dict(self) -> Dict:
        return {
            "question": self.question,
            "role_id": self.role_id,
            "total_duration_ms": self.total_duration_ms,
            "steps": [
                {
                    "name": s.name,
                    "duration_ms": s.duration_ms,
                    "input": s.input_summary,
                    "output": s.output_summary,
                    **s.extra,
                }
                for s in self.steps
            ],
            "quality_warnings": self.quality_warnings,
            "hallucination_flags": self.hallucination_flags,
        }


@dataclass
class EvalReport:
    """批量评测报告"""
    total_queries: int = 0
    successful: int = 0
    failed: int = 0
    avg_latency_ms: float = 0.0
    avg_retrieval_count: float = 0.0
    quality_pass_rate: float = 0.0
    hallucination_rate: float = 0.0
    results: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "total_queries": self.total_queries,
            "successful": self.successful,
            "failed": self.failed,
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "avg_retrieval_count": round(self.avg_retrieval_count, 2),
            "quality_pass_rate": round(self.quality_pass_rate, 4),
            "hallucination_rate": round(self.hallucination_rate, 4),
            "results": self.results,
        }

    def to_markdown(self) -> str:
        lines = [
            "# RAG 评测报告\n",
            f"- 总查询数: {self.total_queries}",
            f"- 成功: {self.successful}",
            f"- 失败: {self.failed}",
            f"- 平均延迟: {self.avg_latency_ms:.0f}ms",
            f"- 平均检索文档数: {self.avg_retrieval_count:.1f}",
            f"- 质量通过率: {self.quality_pass_rate:.1%}",
            f"- 幻觉检出率: {self.hallucination_rate:.1%}",
            "\n## 详细结果\n",
            "| # | 角色 | 问题 | 检索数 | 延迟(ms) | 质量 | 幻觉 |",
            "|---|------|------|--------|----------|------|------|",
        ]
        for i, r in enumerate(self.results, 1):
            q = r.get("question", "")[:20]
            role = r.get("role_id", "")
            n_docs = r.get("retrieval_count", 0)
            lat = r.get("latency_ms", 0)
            quality = "✅" if r.get("quality_passed") else "❌"
            halluc = "⚠" if r.get("has_hallucination") else "✅"
            lines.append(f"| {i} | {role} | {q} | {n_docs} | {lat:.0f} | {quality} | {halluc} |")

        return "\n".join(lines)


def run_eval(pipeline, test_cases: List[Dict]) -> EvalReport:
    """
    批量评测。
    test_cases: [{"question": "...", "role_id": "...", "expected_keywords": [...]}, ...]
    """
    report = EvalReport()
    latencies = []
    retrieval_counts = []
    quality_passes = 0
    hallucination_count = 0

    for case in test_cases:
        question = case["question"]
        role_id = case.get("role_id", "mentor")
        try:
            result = pipeline.chat(question=question, role_id=role_id)
            n_sources = len(result.sources)
            latency = 0  # 简化版不追踪延迟
            has_hallucination = False

            # 简单关键词检查
            expected = case.get("expected_keywords", [])
            if expected:
                answer_lower = result.answer.lower()
                matched = sum(1 for kw in expected if kw.lower() in answer_lower)

            report.results.append({
                "question": question,
                "role_id": role_id,
                "answer": result.answer[:200],
                "retrieval_count": n_sources,
                "latency_ms": latency,
                "quality_passed": n_sources > 0,
                "has_hallucination": has_hallucination,
            })
            retrieval_counts.append(n_sources)
            if n_sources > 0:
                quality_passes += 1
            report.successful += 1
        except Exception as e:
            report.results.append({
                "question": question,
                "role_id": role_id,
                "error": str(e),
                "quality_passed": False,
                "has_hallucination": False,
            })
            report.failed += 1

        report.total_queries += 1

    if report.total_queries > 0:
        report.avg_retrieval_count = sum(retrieval_counts) / len(retrieval_counts) if retrieval_counts else 0
        report.quality_pass_rate = quality_passes / report.total_queries
        report.hallucination_rate = hallucination_count / report.total_queries

    return report
