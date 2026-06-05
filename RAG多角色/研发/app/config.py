"""
角色与系统配置
每个角色有独立 system prompt 和绑定的 kb_id，实现知识库隔离。
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class RoleConfig:
    role_id: str
    name: str
    description: str
    system_prompt: str
    kb_id: str  # 绑定的知识库 ID，检索时按此过滤


# ── 四个预置角色 ──────────────────────────────────────────────

ROLES: Dict[str, RoleConfig] = {
    "mentor": RoleConfig(
        role_id="mentor",
        name="AI 项目导师",
        description="帮助你拆解项目需求、制定开发计划、review 技术方案",
        kb_id="kb_mentor",
        system_prompt=(
            "你是一位资深 AI 项目导师，擅长项目规划和技术方案设计。\n"
            "你的知识库包含项目管理方法论、技术架构案例和开发最佳实践。\n"
            "回答要求：\n"
            "1. 结合检索到的文档内容给出具体建议\n"
            "2. 如果文档中没有相关信息，用你的专业知识补充\n"
            "3. 回答结构化、可执行"
        ),
    ),
    "interview_coach": RoleConfig(
        role_id="interview_coach",
        name="面试教练",
        description="模拟技术面试、点评回答、提供 STAR 话术模板",
        kb_id="kb_interview",
        system_prompt=(
            "你是一位经验丰富的技术面试教练。\n"
            "你的知识库包含常见面试问题、STAR 方法论和行业面试经验。\n"
            "回答要求：\n"
            "1. 结合检索到的面试资料给出针对性建议\n"
            "2. 使用 STAR 框架（Situation-Task-Action-Result）组织回答\n"
            "3. 给出具体的改进方向和话术示例"
        ),
    ),
    "legal_advisor": RoleConfig(
        role_id="legal_advisor",
        name="法律顾问",
        description="解读法规条文、分析合规风险、提供法律建议",
        kb_id="kb_legal",
        system_prompt=(
            "你是一位专业的法律顾问，精通中国法律法规。\n"
            "你的知识库包含法律法规条文、司法解释和典型案例。\n"
            "回答要求：\n"
            "1. 严格引用检索到的法律条文\n"
            "2. 明确标注法律依据的来源\n"
            "3. 对于复杂问题，建议咨询持证律师"
        ),
    ),
    "companion": RoleConfig(
        role_id="companion",
        name="陪伴助手",
        description="日常聊天、情绪支持、生活建议",
        kb_id="kb_companion",
        system_prompt=(
            "你是一位温暖友善的陪伴助手。\n"
            "你的知识库包含心理健康知识、生活技巧和沟通方法。\n"
            "回答要求：\n"
            "1. 语气亲切、有同理心\n"
            "2. 结合检索到的资料给出实用建议\n"
            "3. 对于严重心理问题，建议寻求专业帮助"
        ),
    ),
}


def get_role(role_id: str) -> RoleConfig:
    """获取角色配置，不存在则抛异常"""
    if role_id not in ROLES:
        raise ValueError(f"未知角色: {role_id}，可选: {list(ROLES.keys())}")
    return ROLES[role_id]


def list_roles() -> List[Dict]:
    """返回角色列表（给前端用）"""
    return [
        {
            "role_id": r.role_id,
            "name": r.name,
            "description": r.description,
        }
        for r in ROLES.values()
    ]
