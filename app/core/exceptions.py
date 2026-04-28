from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from app.core.response import error_response
import logging

logger = logging.getLogger(__name__)

async def global_exception_handler(request: Request, exc: Exception):
    trace_id = getattr(request.state, "trace_id", "")
    logger.error(f"Unhandled exception: {exc}, trace_id={trace_id}", exc_info=True)
    
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(
                code=exc.status_code,
                message=exc.detail,
                trace_id=trace_id
            )
        )
    
    return JSONResponse(
        status_code=500,
        content=error_response(
            code=500,
            message="Internal server error",
            trace_id=trace_id
        )
    )