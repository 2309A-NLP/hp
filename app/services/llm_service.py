import os
import json
import random
import logging
import urllib.request
import urllib.error
from pathlib import Path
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


def _project_root() -> Path:
    """
    当前文件：
    app/services/llm_service.py

    parents[0] = app/services
    parents[1] = app
    parents[2] = 项目根目录
    """
    return Path(__file__).resolve().parents[2]


def _read_dotenv_value(name: str) -> str:
    """
    手动读取项目根目录 .env。
    """
    env_path = _project_root() / ".env"

    if not env_path.exists():
        return ""

    try:
        lines = env_path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        lines = env_path.read_text(encoding="gbk", errors="ignore").splitlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            continue

        if "=" not in line:
            continue

        key, value = line.split("=", 1)

        key = key.strip()
        value = value.strip()

        if key == name:
            if (value.startswith('"') and value.endswith('"')) or (
                value.startswith("'") and value.endswith("'")
            ):
                value = value[1:-1]

            return value.strip()

    return ""


def _get_env(name: str, default: str = "") -> str:
    """
    优先读取项目根目录 .env。
    如果 .env 没有，再读系统环境变量。
    """
    dotenv_value = _read_dotenv_value(name)

    if dotenv_value:
        return dotenv_value.strip()

    value = os.getenv(name)

    if value is not None and str(value).strip() != "":
        return str(value).strip()

    return default


def _mock_llm(role_type: str, context_cards: Optional[List[Dict]] = None) -> str:
    """
    模拟大模型回答。
    """
    base_responses = _MOCK_RESPONSES.get(role_type, _MOCK_RESPONSES["friend"])
    response = random.choice(base_responses)

    if context_cards:
        card = random.choice(context_cards)
        response += f"（参考来源：《{card.get('file_name', '未知文件')}》第{card.get('page_num', '?')}页）"

    return response


def _normalize_base_url(base_url: str) -> str:
    """
    支持：
    https://api.xxx.com/v1
    或：
    https://api.xxx.com/v1/chat/completions
    """
    base_url = base_url.strip().rstrip("/")

    if base_url.endswith("/chat/completions"):
        return base_url

    return f"{base_url}/chat/completions"


def _call_openai_compatible_llm(prompt: str) -> str:
    """
    调用 OpenAI 兼容接口。
    适用于 DeepSeek / Qwen / Xiaomi MiMo / OpenAI-compatible API。
    """
    api_key = _get_env("LLM_API_KEY")
    base_url = _get_env("LLM_BASE_URL")
    model = _get_env("LLM_MODEL")
    temperature = float(_get_env("LLM_TEMPERATURE", "0.3"))
    timeout = int(_get_env("LLM_TIMEOUT", "60"))
    max_tokens = int(_get_env("LLM_MAX_TOKENS", "1000"))

    if not api_key:
        raise ValueError("LLM_API_KEY 未配置")

    if not base_url:
        raise ValueError("LLM_BASE_URL 未配置")

    if not model:
        raise ValueError("LLM_MODEL 未配置")

    url = _normalize_base_url(base_url)

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "你是一个严谨、可靠的中文智能助手。请优先依据用户提供的知识库资料回答，不要编造资料中不存在的内容。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False
    }

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    request = urllib.request.Request(
        url=url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response_text = response.read().decode("utf-8")
            result = json.loads(response_text)

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"LLM HTTPError: status={e.code}, body={error_body}")

    except urllib.error.URLError as e:
        raise RuntimeError(f"LLM URLError: {e}")

    choices = result.get("choices", [])

    if not choices:
        raise RuntimeError(f"LLM 返回结果中没有 choices：{result}")

    message = choices[0].get("message", {})
    content = message.get("content", "")

    if not content:
        raise RuntimeError(f"LLM 返回结果中没有 content：{result}")

    return content.strip()


def call_llm(
    prompt: str,
    role_type: str = "friend",
    context_cards=None
) -> dict:
    """
    统一的大模型调用入口。
    """
    provider = _get_env("LLM_PROVIDER", "mock").lower()

    logger.info(f"当前 LLM_PROVIDER={provider}")

    try:
        if provider == "mock":
            answer = _mock_llm(
                role_type=role_type,
                context_cards=context_cards
            )

            return {
                "success": True,
                "provider": "mock",
                "answer": answer,
                "error": None
            }

        if provider in [
            "openai",
            "openai_compatible",
            "deepseek",
            "qwen",
            "mimo",
            "xiaomi"
        ]:
            answer = _call_openai_compatible_llm(prompt=prompt)

            return {
                "success": True,
                "provider": provider,
                "answer": answer,
                "error": None
            }

        answer = _mock_llm(
            role_type=role_type,
            context_cards=context_cards
        )

        return {
            "success": True,
            "provider": "mock_fallback",
            "answer": answer,
            "error": f"未知 LLM_PROVIDER={provider}"
        }

    except Exception as e:
        logger.exception(f"LLM 调用异常: {e}")

        return {
            "success": False,
            "provider": provider,
            "answer": f"大模型调用失败：{str(e)}",
            "error": str(e)
        }