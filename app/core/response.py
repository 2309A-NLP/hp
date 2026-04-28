from typing import Any, Optional

def success_response(data: Any = None, message: str = "success", trace_id: str = "") -> dict:
    return {
        "code": 200,
        "message": message,
        "data": data,
        "trace_id": trace_id
    }

def error_response(code: int = 500, message: str = "error", trace_id: str = "") -> dict:
    return {
        "code": code,
        "message": message,
        "data": None,
        "trace_id": trace_id
    }