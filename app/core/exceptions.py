"""统一业务异常定义

所有可预期的业务错误都继承 :class:`BizError`，由全局异常处理器统一转换为标准响应。
"""

from typing import Any


class BizError(Exception):
    """业务异常基类

    子类通过类属性声明默认的 HTTP 状态码、错误码和提示信息；
    抛出时也可以在构造函数里临时覆盖。
    """

    status_code: int = 400
    code: str = "BUSINESS_ERROR"
    message: str = "业务处理失败"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        status_code: int | None = None,
        **extra: Any,
    ) -> None:
        if message is not None:
            self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        # 附加信息（如出错的资源 ID 等），随响应 detail 一起返回
        self.extra: dict[str, Any] = extra
        super().__init__(self.message)


class NotFoundError(BizError):
    """资源不存在"""

    status_code = 404
    code = "NOT_FOUND"
    message = "请求的资源不存在"


class ParamError(BizError):
    """业务参数不合法"""

    status_code = 400
    code = "PARAM_ERROR"
    message = "请求参数不合法"
