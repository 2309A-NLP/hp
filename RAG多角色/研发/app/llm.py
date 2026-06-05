"""
LLM 客户端
接入 OpenAI 兼容 API（支持 MiMo、DeepSeek、OpenAI 等）。
使用 urllib 标准库，不额外依赖 httpx/requests。
"""

import json
import os
import urllib.request
import urllib.error
from typing import Dict, Generator, List, Optional


class LLMClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.environ.get("LLM_API_KEY", "")
        self.base_url = (base_url or os.environ.get("LLM_BASE_URL", "")).rstrip("/")
        self.model = model or os.environ.get("LLM_MODEL", "")

    def chat(
        self,
        messages: List[Dict],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """非流式聊天，返回完整文本"""
        body = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        resp = self._request(body)
        return resp["choices"][0]["message"]["content"]

    def chat_stream(
        self,
        messages: List[Dict],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> Generator[str, None, None]:
        """流式聊天，逐块 yield"""
        body = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        req = urllib.request.Request(
            url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw_buf = b""
                while True:
                    chunk = resp.read(1024)
                    if not chunk:
                        break
                    raw_buf += chunk
                    # 按换行分割，保留不完整的尾部字节
                    while b"\n" in raw_buf:
                        line_bytes, raw_buf = raw_buf.split(b"\n", 1)
                        line = line_bytes.decode("utf-8", errors="ignore").strip()
                        if not line or line == "data: [DONE]":
                            continue
                        if line.startswith("data: "):
                            try:
                                data = json.loads(line[6:])
                                content = data["choices"][0].get("delta", {}).get("content", "")
                                if content:
                                    yield content
                            except (json.JSONDecodeError, KeyError, IndexError):
                                continue
                # 处理尾部残留
                if raw_buf:
                    line = raw_buf.decode("utf-8", errors="ignore").strip()
                    if line.startswith("data: ") and line != "data: [DONE]":
                        try:
                            data = json.loads(line[6:])
                            content = data["choices"][0].get("delta", {}).get("content", "")
                            if content:
                                yield content
                        except (json.JSONDecodeError, KeyError, IndexError):
                            pass
        except Exception as e:
            yield f"[流式请求失败] {e}"

    def _request(self, body: dict) -> dict:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        req = urllib.request.Request(
            url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", errors="ignore")[:300]
            raise RuntimeError(f"LLM API 错误 {e.code}: {err}")
        except Exception as e:
            raise RuntimeError(f"LLM 请求失败: {e}")


# ── 模拟客户端（测试用） ─────────────────────────────────────

class MockLLMClient(LLMClient):
    """返回固定回答的 Mock LLM，用于单元测试"""

    def __init__(self):
        pass  # 不需要真实配置

    def chat(self, messages: List[Dict], **kwargs) -> str:
        user_msg = ""
        for m in reversed(messages):
            if m["role"] == "user":
                user_msg = m["content"]
                break
        # 提取 context 部分作为"回答"
        if "文档内容" in user_msg:
            return f"[Mock 回答] 根据文档内容，关于您的问题：{user_msg[:100]}..."
        return f"[Mock 回答] {user_msg[:200]}"

    def chat_stream(self, messages: List[Dict], **kwargs) -> Generator[str, None, None]:
        answer = self.chat(messages)
        for char in answer:
            yield char
