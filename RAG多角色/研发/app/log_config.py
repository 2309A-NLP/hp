"""
日志配置
统一的日志格式，支持控制台 + 内存缓冲（供前端查看）。
"""

import logging
import time
from collections import deque
from typing import List, Dict


# ── 内存日志缓冲（最近 200 条，供前端 /api/logs 读取） ─────

_log_buffer: deque = deque(maxlen=200)


class MemoryHandler(logging.Handler):
    """将日志写入内存 deque，供 API 读取"""

    def emit(self, record):
        try:
            entry = {
                "time": time.strftime("%H:%M:%S", time.localtime(record.created)),
                "level": record.levelname,
                "logger": record.name,
                "message": self.format(record),
            }
            _log_buffer.append(entry)
        except Exception:
            pass


def get_recent_logs(n: int = 50) -> List[Dict]:
    """获取最近 n 条日志"""
    items = list(_log_buffer)
    return items[-n:]


# ── 初始化 ──────────────────────────────────────────────

def setup_logging(level: str = "INFO"):
    """配置全局日志"""
    log_level = getattr(logging, level.upper(), logging.INFO)

    # 格式
    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-5s %(name)-12s | %(message)s",
        datefmt="%H:%M:%S",
    )

    # 控制台
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    console.setLevel(log_level)

    # 内存
    memory = MemoryHandler()
    memory.setFormatter(fmt)
    memory.setLevel(log_level)

    # 根 logger
    root = logging.getLogger()
    root.setLevel(log_level)
    # 清除已有 handler 避免重复
    root.handlers.clear()
    root.addHandler(console)
    root.addHandler(memory)

    # 降低第三方库日志
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    return logging.getLogger("personarag")
