from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core.config import settings
from app.core.handlers import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.modules.chat_thread.router import router as chat_thread_router
from app.modules.product.router import router as product_router

# 日志配置
configure_logging(settings.logging.level)
# 获取日志记录器
logger = get_logger(__name__)


# 初始化生命周期钩子
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer, close_checkpointer
    try:
        # 1.导入数据库管理函数，完成初始化
        await check_database()
        await init_checkpointer()
        yield
    finally:
        # 2.关闭数据库连接池
        logger.info("应用关闭中... ")
        await close_checkpointer()
        await close_database()


# 初始化 FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)

# 注册全局异常处理器
register_exception_handlers(app)

# 注册业务路由
app.include_router(product_router)
# 注册聊天会话路由
app.include_router(chat_thread_router)


# 测试接口,健康检查
@app.get("/healthy", summary="健康检查接口")
async def healthy() -> dict[str, str]:
    logger.info("健康检测接口正常调用")
    return {"status": "OK"}


if __name__ == "__main__":
    import sys
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
