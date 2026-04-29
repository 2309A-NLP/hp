import os
import random
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


_MOCK_RESPONSES = {
    "friend": [
        "哎呀，听起来你最近是真的有点累。先别急着把自己逼太狠，缓一缓也不丢人。",
        "你这不是一点压力都没有，是压力已经开始提醒你该停一下了。先喝口水，慢慢说。",
        "我在呢。你先别一个人硬扛，跟我说说最压着你的那件事是什么。"
    ],
    "doctor": [
        "根据资料，血压管理通常包括低盐饮食、规律运动、监测血压和遵医嘱用药。（仅供参考，请遵医嘱）",
        "如果血压持续高于正常范围，建议尽快咨询医生，评估是否需要调整生活方式或用药。（仅供参考，请遵医嘱）",
        "建议规律记录血压变化，并结合年龄、基础疾病和医生建议综合判断。（仅供参考，请遵医嘱）"
    ],
    "lawyer": [
        "根据相关法律规定，个人信息处理应遵循合法、正当、必要和诚信原则。",
        "如果涉及个人信息处理，通常需要关注告知、同意、处理目的、保存期限和安全措施。",
        "具体法律适用需要结合事实情况判断，建议保留证据并咨询专业律师。"
    ],
    "psychologist": [
        "听起来你最近压力已经不只是‘有点累’，而是身体也开始跟着紧绷了。你可以先慢一点，我们先看看这种喘不过气是什么时候最明显。",
        "你能说出‘压力很大’已经很重要了。先别急着解决所有问题，我们可以先把最压着你的那一件事找出来。",
        "这种感觉可能让你很难受。你可以先试着描述一下：是心慌、胸闷，还是脑子停不下来？"
    ]
}


def _mock_llm(role_type: str, context_cards: Optional[List[Dict]] = None) -> str:
    """模拟大模型回答"""
    base_responses = _MOCK_RESPONSES.get(role_type, _MOCK_RESPONSES["friend"])
    response = random.choice(base_responses)

    if context_cards:
        card = random.choice(context_cards)
        response += f"（参考来源：《{card.get('file_name', '未知文件')}》第{card.get('page_num', '?')}页）"

    return response


def _real_llm_placeholder(prompt: str) -> str:
    """
    真实大模型占位函数。
    以后接 OpenAI / DeepSeek / Qwen 时，在这里实现。
    """
    logger.warning("真实大模型暂未启用，自动降级为模拟模型")
    return ""

def call_llm(
    prompt: str,
    role_type: str = "friend",
    context_cards=None
) -> dict:
    """
    统一的大模型调用入口。
    返回结构化结果，而不是只返回字符串。
    """

    provider = os.getenv("LLM_PROVIDER", "mock")
    api_key = os.getenv("LLM_API_KEY", "")

    logger.info(f"当前 LLM_PROVIDER={provider}")

    try:
        # 1. 使用模拟模型
        if provider == "mock":
            answer = _mock_llm(role_type=role_type, context_cards=context_cards)
            return {
                "success": True,
                "provider": "mock",
                "answer": answer,
                "error": None
            }

        # 2. 没有 API Key，降级为模拟模型
        if not api_key:
            logger.warning("未配置 LLM_API_KEY，降级为模拟大模型")
            answer = _mock_llm(role_type=role_type, context_cards=context_cards)
            return {
                "success": True,
                "provider": "mock_fallback",
                "answer": answer,
                "error": "LLM_API_KEY 未配置"
            }

        # 3. 真实模型暂未启用，先降级
        logger.warning("真实大模型暂未启用，降级为模拟大模型")
        answer = _mock_llm(role_type=role_type, context_cards=context_cards)
        return {
            "success": True,
            "provider": "mock_fallback",
            "answer": answer,
            "error": "真实大模型暂未启用"
        }

    except Exception as e:
        logger.exception(f"LLM 调用异常: {e}")
        return {
            "success": False,
            "provider": provider,
            "answer": "大模型调用失败，请稍后再试。",
            "error": str(e)
        }