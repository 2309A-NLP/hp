"""
Anti-hallucination postprocess 模块
简单正则后处理：标记可能的幻觉内容。
"""

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class HallucinationFlag:
    pattern: str
    matched_text: str
    position: int
    severity: str  # "warning" / "info"


@dataclass
class PostprocessResult:
    original: str
    cleaned: str
    flags: List[HallucinationFlag] = field(default_factory=list)
    has_warnings: bool = False


# 常见幻觉模式
HALLUCINATION_PATTERNS = [
    # 虚假引用
    (r'根据\d{4}年[的]?.*?报告', "warning", "可能的虚假年份引用"),
    (r'据.*?统计.*?\d+%', "warning", "可能的虚假统计数据"),
    (r'研究表明.*?达到.*?\d+', "warning", "可能的虚假研究引用"),
    # 过度绝对化
    (r'(?:一定|肯定|绝对|必然|百分之百)', "info", "过度绝对化表述"),
    # 虚假来源
    (r'(?:据世界卫生组织|据国家统计局|据教育部)', "warning", "可能的虚假权威来源"),
]


def detect_hallucination(answer: str, context: str = "") -> PostprocessResult:
    """
    检测答案中的潜在幻觉内容。
    返回标记后的结果，不修改答案内容（仅添加警告）。
    """
    flags: List[HallucinationFlag] = []

    for pattern, severity, desc in HALLUCINATION_PATTERNS:
        for match in re.finditer(pattern, answer):
            matched_text = match.group()
            # 如果有上下文，检查匹配内容是否在上下文中出现
            if context and matched_text in context:
                continue  # 上下文中有依据，跳过
            flags.append(HallucinationFlag(
                pattern=desc,
                matched_text=matched_text,
                position=match.start(),
                severity=severity,
            ))

    has_warnings = any(f.severity == "warning" for f in flags)

    return PostprocessResult(
        original=answer,
        cleaned=answer,  # 不修改内容，仅标记
        flags=flags,
        has_warnings=has_warnings,
    )


def add_hallucination_disclaimer(answer: str, flags: List[HallucinationFlag]) -> str:
    """如果有高风险幻觉标记，在答案末尾添加免责声明"""
    warnings = [f for f in flags if f.severity == "warning"]
    if not warnings:
        return answer

    disclaimer_parts = []
    for w in warnings:
        disclaimer_parts.append(f"⚠ {w.pattern}：「{w.matched_text}」")

    disclaimer = "\n\n---\n⚠ 以下内容可能需要进一步核实：\n" + "\n".join(disclaimer_parts)
    return answer + disclaimer
