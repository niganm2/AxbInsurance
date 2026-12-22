from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schema import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository

from fastapi.sse import ServerSentEvent


class ChatService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.agent = agent
        self.repository = ChatThreadRepository(session)

    async def chat_stream(self, user_id: int, request: ChatRequest):
        """实现 agent 流式对话的函数"""

        # 0.校验,判断当前thread_id是否属于当前用户
        chat_thread = await self.repository.required_owner(user_id, request.thread_id)
        if not chat_thread:
            #指定会话不属于当前用户
            raise ChatThreadNotFoundError()

        # 1.组织消息
        _input = {"messages": [HumanMessage(request.message)]}
        # 2.组织 config
        config: RunnableConfig = {"configurable": {"thread_id": str(request.thread_id)}}

        # 3.调用 agent
        stream =  self.agent.astream(
            _input,
            config,
            stream_mode="messages",
        )

        # 4.返回结构
        # 每个元素是 (message_chunk, metadata)，metadata 里有 langgraph_node 标识来自哪个节点
        async for chunk, metadata in stream:
            if metadata.get("langgraph_node") == "model" and chunk.text:
                yield ServerSentEvent(data=chunk.text, event="message")

        yield ServerSentEvent(data="END", event="done")
