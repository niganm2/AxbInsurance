"""全局异常处理器

统一把各类异常转换为标准 JSON 响应：
- :class:`BizError`        业务异常 -> 按异常自带的状态码/错误码返回
- :class:`HTTPException`    FastAPI 内置 HTTP 异常
- :class:`RequestValidationError` 请求参数校验失败 -> 422
- :class:`Exception`        未捕获的兜底异常 -> 500
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import BizError
from app.core.logging import get_logger

logger = get_logger(__name__)


async def biz_error_handler(request: Request, exc: BizError) -> JSONResponse:
    """业务异常：记录警告日志，按异常声明的状态码返回"""
    logger.warning(
        "业务异常",
        code=exc.code,
        message=exc.message,
        path=request.url.path,
    )
    body: dict[str, object] = {"code": exc.code, "message": exc.message}
    if exc.extra:
        body["detail"] = jsonable_encoder(exc.extra)
    return JSONResponse(status_code=exc.status_code, content=body)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """FastAPI HTTP 异常：保留原始状态码与 detail"""
    message = exc.detail if isinstance(exc.detail, str) else "请求错误"
    logger.warning(
        "HTTP异常",
        status=exc.status_code,
        message=message,
        path=request.url.path,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": "HTTP_ERROR",
            "message": message,
            "detail": jsonable_encoder(exc.detail),
        },
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """参数校验失败：422，返回结构化的字段错误列表"""
    errors = jsonable_encoder(exc.errors())
    logger.warning("参数校验失败", path=request.url.path, errors=errors)
    return JSONResponse(
        status_code=422,
        content={
            "code": "VALIDATION_ERROR",
            "message": "请求参数校验失败",
            "detail": errors,
        },
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """未捕获异常：记录完整堆栈，非调试模式下不向外暴露内部信息"""
    logger.exception("未捕获异常", path=request.url.path)
    message = str(exc) if settings.app.debug else "服务器内部错误"
    return JSONResponse(
        status_code=500,
        content={"code": "INTERNAL_ERROR", "message": message},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """在应用上注册全部全局异常处理器"""
    app.add_exception_handler(BizError, biz_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
