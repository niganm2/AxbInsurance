from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import ChatThread


class ChatThreadRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    # 添加聊天会话
    async def add(self, chat_thread: ChatThread):
        self.session.add(chat_thread)

    # 根据用户ID获取聊天会话列表
    async def list_by_user(self, user_id: int) -> list[ChatThread]:
        result = await self.session.scalars(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(
                ChatThread.updated_at.desc(),
                ChatThread.created_at.desc(),
            )
        )
        return list(result.all())

    # 根据用户ID和会话ID获取会话
    async def find_owned(
            self,
            thread_id: UUID,
            user_id: int,
    ) -> ChatThread | None:
        return await self.session.scalar(
            select(ChatThread).where(
                ChatThread.id == thread_id,
                ChatThread.user_id == user_id,
            )
        )

    # 删除会话
    async def delete(self, thread: ChatThread) -> None:
        await self.session.delete(thread)

    async def required_owner(self, user_id: int, id: UUID):
        """校验指定会话是否属于指定用户"""
        return await self.session.scalar(
            select(ChatThread).where(
                ChatThread.id == id,
                ChatThread.user_id == user_id,
            )
        )
