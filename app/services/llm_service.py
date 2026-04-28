import random
from typing import List, Dict

# 模拟 LLM 回答库，用于演示
_MOCK_RESPONSES = {
    "friend": [
        "哎呀，听到你这么说我也跟着揪心呢～愿意多跟我聊聊吗？我一直在你身边。",
        "抱抱你～虽然我不能给专业建议，但我会一直在这里听你说。",
        "这种感觉一定很辛苦吧，谢谢你愿意告诉我。要不我们一起做点开心的事？"
    ],
    "doctor": [
        "根据资料，血压控制良好的关键是低盐饮食、规律运动和遵医嘱服药。（仅供参考，请遵医嘱）",
        "您的收缩压如果持续高于140mmHg，应该尽快咨询医生，可能需要调整用药方案。（仅供参考，请遵医嘱）",
        "建议每周至少测量两次血压，保持记录，并定期到医院复查。（仅供参考，请遵医嘱）"
    ],
    "lawyer": [
        "依据《个人信息保护法》第五十一条，个人信息处理者应当采取必要措施保障信息安全。",
        "根据《个人信息保护法》第十三条，处理个人信息应当事先告知并取得同意。",
        "按照相关法律规定，您有权要求处理者删除您的个人信息，具体可参照第二十八条。"
    ]
}

def call_llm(prompt: str, role_type: str = "friend", context_cards: List[Dict] = None) -> str:
    """
    调用大模型生成回答（目前使用模拟数据，后续可替换为真实 API）。
    参数:
        prompt: 构建好的完整提示词（模拟模式下未直接使用）
        role_type: 角色类型 (friend/doctor/lawyer)
        context_cards: 检索到的知识卡片列表，用于生成引用
    返回:
        模型生成的回答文本
    """
    # 模拟选择回答
    base_responses = _MOCK_RESPONSES.get(role_type, _MOCK_RESPONSES["friend"])
    response = random.choice(base_responses)
    
    # 如果有上下文卡片，随机添加一个引用标记（模拟）
    if context_cards:
        card = random.choice(context_cards)
        response += f"（参考来源：《{card.get('file_name', '未知文件')}》第{card.get('page_num', '?')}页）"
    
    return response