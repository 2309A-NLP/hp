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


def get_history(session_id: str, limit: int = None) -> str:
    """
    从 Redis 读取最近几轮对话历史。
    如果 Redis 不可用，返回空字符串，不影响聊天主流程。
    """
    if not session_id:
        return ""

    if limit is None:
        limit = getattr(settings, "MEMORY_HISTORY_LIMIT", 10)

    try:
        r = get_redis_client()
        key = f"chat:history:{session_id}"

        messages = r.lrange(key, -limit, -1)

        history_lines = []
        for item in messages:
            try:
                msg = json.loads(item)
                role = msg.get("role", "")
                content = msg.get("content", "")

                if role == "user":
                    role_name = "用户"
                elif role == "assistant":
                    role_name = "助手"
                else:
                    role_name = role

                history_lines.append(f"{role_name}: {content}")
            except Exception:
                continue

        return "\n".join(history_lines)

    except Exception:
        return ""


def add_message(session_id: str, role: str, content: str, max_len: int = None):
    """
    把一条消息写入 Redis。
    如果 Redis 不可用，不影响主流程。
    """
    if not session_id:
        return

    if max_len is None:
        max_len = getattr(settings, "MEMORY_MAX_MESSAGES", 20)

    try:
        r = get_redis_client()
        key = f"chat:history:{session_id}"

        msg = {
            "role": role,
            "content": content
        }

        r.rpush(key, json.dumps(msg, ensure_ascii=False))
        r.ltrim(key, -max_len, -1)
        r.expire(key, 60 * 60 * 24)

    except Exception:
        return


def clear_history(session_id: str):
    """
    清空某个会话历史。
    如果 Redis 不可用，不影响主流程。
    """
    if not session_id:
        return

    try:
        r = get_redis_client()
        key = f"chat:history:{session_id}"
        r.delete(key)

    except Exception:
        return