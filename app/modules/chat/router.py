from typing import Annotated

from fastapi import APIRouter, Request, Depends, Header
from fastapi.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.chat.schema import ChatRequest
from .service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与 ai 对话接口"])


def get_chat_service(
        http_request: Request,
        session: AsyncSession = Depends(get_session)
) -> ChatService:
    # 1. 创建 chatservice
    agent = http_request.app.state.agent
    return ChatService(session, agent)


@router.post("", response_class=EventSourceResponse)
async def chat(
        request: ChatRequest,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatService = Depends(get_chat_service)
):
    # Generator,用 yield 不断生成内容，形成动态列表
    async for sse in service.chat_stream(user_id, request):
        yield sse

