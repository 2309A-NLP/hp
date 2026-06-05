"""
Quality Gate 模块
简单质量门禁：检查检索相关性和答案是否基于文档。
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class QualityCheck:
    name: str
    passed: bool
    detail: str


@dataclass
class QualityReport:
    checks: List[QualityCheck] = field(default_factory=list)
    overall_passed: bool = True
    warnings: List[str] = field(default_factory=list)

    def add(self, name: str, passed: bool, detail: str = ""):
        self.checks.append(QualityCheck(name=name, passed=passed, detail=detail))
        if not passed:
            self.overall_passed = False
            self.warnings.append(f"[{name}] {detail}")


def check_retrieval_relevance(
    results: list,
    min_score: float = 0.01,
) -> QualityCheck:
    """检查检索结果是否有足够相关性"""
    if not results:
        return QualityCheck(name="retrieval_relevance", passed=False, detail="未检索到任何文档")
    best_score = max(r.score for r in results)
    if best_score < min_score:
        return QualityCheck(
            name="retrieval_relevance",
            passed=False,
            detail=f"最高相关度 {best_score:.4f} < 阈值 {min_score}",
        )
    return QualityCheck(name="retrieval_relevance", passed=True, detail=f"最高相关度 {best_score:.4f}")


def check_answer_groundedness(
    answer: str,
    context: str,
) -> QualityCheck:
    """
    简单检查答案是否基于检索上下文。
    方法：计算答案中关键字符在上下文中的覆盖率。
    """
    if not answer or not context:
        return QualityCheck(name="answer_groundedness", passed=False, detail="答案或上下文为空")

    # 提取答案中的关键词（长度>=2的连续中文字符或英文单词）
    import re
    answer_keywords = set(re.findall(r'[\u4e00-\u9fff]{2,}|[a-zA-Z]{3,}', answer))
    if not answer_keywords:
        return QualityCheck(name="answer_groundedness", passed=True, detail="无关键词可检查")

    context_lower = context.lower()
    matched = sum(1 for kw in answer_keywords if kw.lower() in context_lower)
    ratio = matched / len(answer_keywords)

    if ratio < 0.1:
        return QualityCheck(
            name="answer_groundedness",
            passed=False,
            detail=f"答案关键词在上下文中覆盖率仅 {ratio:.0%}，可能包含幻觉",
        )
    return QualityCheck(name="answer_groundedness", passed=True, detail=f"覆盖率 {ratio:.0%}")


def run_quality_gates(
    results: list,
    answer: str,
    context: str,
    min_score: float = 0.01,
) -> QualityReport:
    """运行所有质量门禁"""
    report = QualityReport()
    report.add(*check_retrieval_relevance(results, min_score=min_score).__dict__.values())
    report.add(*check_answer_groundedness(answer, context).__dict__.values())
    return report
