import os
from app.services.role_service import get_role_by_id
from sqlalchemy.orm import Session

# 模板文件存放的目录
PROMPT_DIR = os.path.join(os.path.dirname(__file__), "../prompts")

def load_prompt_template(role_type: str) -> str:
    """根据角色类型加载对应的 Prompt 模板文件"""
    file_map = {
        "friend": "friend.txt",
        "doctor": "doctor.txt",
        "lawyer": "lawyer.txt",
        "psychologist": "psychologist.txt"
    }
    file_name = file_map.get(role_type)
    if not file_name:
        return ""
    
    file_path = os.path.join(PROMPT_DIR, file_name)
    if not os.path.exists(file_path):
        return ""
    
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def build_prompt(
    db: Session,
    role_id: int,
    query: str,
    history: str = "",
    context: str = ""
) -> str:
    """
    根据角色 ID 构建最终发送给 LLM 的 Prompt
    """
    # 1. 获取角色信息
    role = get_role_by_id(db, role_id)
    if not role:
        return ""
    
    # 2. 加载模板
    template = load_prompt_template(role.type)
    if not template:
        return ""
    
    # 3. 替换占位符
    prompt = template.format(
        history=history if history else "（无对话历史）",
        context=context if context else "（暂无相关知识）",
        query=query
    )
    
    return prompt