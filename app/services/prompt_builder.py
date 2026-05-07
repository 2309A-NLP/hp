from pathlib import Path
from typing import Any, Dict, List, Optional, Union


PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


ROLE_TEMPLATE_MAP = {
    "friend": "friend.txt",
    "doctor": "doctor.txt",
    "lawyer": "lawyer.txt",
    "psychologist": "psychologist.txt",
}


def _get_role_type(role: Any) -> str:
    """
    兼容不同角色字段名。

    有些项目里角色类型叫：
        role.type

    有些项目里叫：
        role.role_type
    """
    if not role:
        return "general"

    return (
        getattr(role, "type", None)
        or getattr(role, "role_type", None)
        or "general"
    )


def _load_role_template(role_type: Optional[str]) -> str:
    """
    根据 role_type 加载角色 prompt 模板。
    如果找不到对应模板，就返回通用助手模板。
    """
    if not role_type:
        return "你是一个认真、耐心、可靠的智能助手。"

    filename = ROLE_TEMPLATE_MAP.get(role_type)

    if not filename:
        return "你是一个认真、耐心、可靠的智能助手。"

    path = PROMPT_DIR / filename

    if not path.exists():
        return "你是一个认真、耐心、可靠的智能助手。"

    return path.read_text(encoding="utf-8")


def _format_history(history: Optional[Union[str, List[Dict[str, Any]]]]) -> str:
    """
    兼容两种 history：

    1. 字符串：
       "用户：你好\n助手：你好"

    2. 列表：
       [
           {"role": "user", "content": "..."},
           {"role": "assistant", "content": "..."}
       ]
    """
    if not history:
        return "无历史对话。"

    if isinstance(history, str):
        return history.strip() if history.strip() else "无历史对话。"

    if isinstance(history, list):
        lines = []

        for item in history:
            if not isinstance(item, dict):
                continue

            role = item.get("role", "unknown")
            content = item.get("content", "")

            if not content:
                continue

            if role == "user":
                lines.append(f"用户：{content}")
            elif role == "assistant":
                lines.append(f"助手：{content}")
            else:
                lines.append(f"{role}：{content}")

        return "\n".join(lines) if lines else "无历史对话。"

    return str(history)


def _format_context(contexts: Optional[List[Dict[str, Any]]]) -> str:
    """
    格式化 RAG 检索结果。
    """
    if not contexts:
        return "未从知识库中检索到相关资料。"

    blocks = []

    for index, item in enumerate(contexts, start=1):
        if not isinstance(item, dict):
            continue

        text = item.get("text", "")
        file_name = item.get("file_name", "未知文件")
        page_num = item.get("page_num", "未知页码")
        score = item.get("score", "")

        if not text:
            continue

        source_line = f"来源：{file_name}，页码：{page_num}"

        if score != "":
            source_line += f"，相关度：{score}"

        block = f"""[资料 {index}]
{source_line}
内容：
{text}
"""
        blocks.append(block)

    return "\n".join(blocks) if blocks else "未从知识库中检索到相关资料。"


def build_prompt(
    role: Any = None,
    query: str = "",
    history: Optional[Union[str, List[Dict[str, Any]]]] = None,
    contexts: Optional[List[Dict[str, Any]]] = None,
    context: Optional[List[Dict[str, Any]]] = None,
    references: Optional[List[Dict[str, Any]]] = None,
    **kwargs
) -> str:
    """
    构造最终发送给大模型的 prompt。

    兼容：
    - history 可以是字符串，也可以是列表
    - 检索结果可以叫 contexts / context / references
    - 多余参数用 **kwargs 接住
    """

    final_contexts = (
        contexts
        or context
        or references
        or kwargs.get("docs")
        or kwargs.get("retrieved_docs")
        or []
    )

    role_name = getattr(role, "name", "默认助手") if role else "默认助手"
    role_type = _get_role_type(role)
    role_description = getattr(role, "description", "") if role else ""

    role_template = _load_role_template(role_type)
    history_text = _format_history(history)
    context_text = _format_context(final_contexts)

    prompt = f"""
# 角色设定

你的角色名称是：{role_name}

角色类型是：{role_type}

角色描述：
{role_description or "无"}

角色行为要求：
{role_template}

---

# 回答规则

你必须严格遵守以下规则：

1. 如果【知识库资料】中有相关内容，必须优先依据知识库资料回答。
2. 不要编造知识库中不存在的事实。
3. 如果知识库资料不足以回答问题，要明确说明“知识库中没有找到足够依据”。
4. 回答要自然、清楚、具体，不要机械复制资料。
5. 如果资料中包含来源文件名和页码，回答时可以简要提到依据来自相关资料。
6. 如果用户的问题和知识库完全无关，可以正常回答，但要说明“当前知识库资料未提供相关依据”。

---

# 历史对话

{history_text}

---

# 知识库资料

{context_text}

---

# 用户问题

{query}

---

# 请开始回答
""".strip()

    return prompt