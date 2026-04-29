import json
import redis
from app.core.config import settings


def get_redis_client():
    """
    创建 Redis 客户端
    """
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        decode_responses=True
    )


def get_history(session_id: str, limit: int = 10) -> str:
    """
    从 Redis 读取最近几轮对话历史
    """
    if not session_id:
        return ""

    r = get_redis_client()
    key = f"chat:history:{session_id}"

    messages = r.lrange(key, -limit, -1)

    history_lines = []
    for item in messages:
        try:
            msg = json.loads(item)
            role = msg.get("role", "")
            content = msg.get("content", "")
            history_lines.append(f"{role}: {content}")
        except Exception:
            continue

    return "\n".join(history_lines)


def add_message(session_id: str, role: str, content: str, max_len: int = 20):
    """
    把一条消息写入 Redis
    """
    if not session_id:
        return

    r = get_redis_client()
    key = f"chat:history:{session_id}"

    msg = {
        "role": role,
        "content": content
    }

    r.rpush(key, json.dumps(msg, ensure_ascii=False))

    # 只保留最近 max_len 条
    r.ltrim(key, -max_len, -1)

    # 设置过期时间：24小时
    r.expire(key, 60 * 60 * 24)


def clear_history(session_id: str):
    """
    清空某个会话历史
    """
    if not session_id:
        return

    r = get_redis_client()
    key = f"chat:history:{session_id}"
    r.delete(key)