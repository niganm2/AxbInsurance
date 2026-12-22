from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core.config import settings
from app.core.handlers import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.modules.chat_thread.router import router as chat_thread_router
from app.modules.product.router import router as product_router
from app.modules.chat.router import router as chat_router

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
    from app.agents.insurance_advisor import init_insurance_agent
    try:
        # 1.导入数据库管理函数，完成初始化
        await check_database()
        # 2.初始化 Checkpointer 连接池
        checkpointer =await init_checkpointer()
        # 3.初始化 agent,并将其保存在FastAPI的全局state中，一切进入FastAPI的请求都会共享这个State
        app.state.agent = await init_insurance_agent(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        # 4.关闭数据库连接池
        await close_database()
        # 5.关闭 Checkpointer 连接池
        await close_checkpointer()


# 初始化 FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)

# 注册全局异常处理器
register_exception_handlers(app)
# ai 会话路由
app.include_router(chat_router)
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
