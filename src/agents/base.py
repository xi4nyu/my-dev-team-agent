"""
Agent基类模块
定义所有Agent的通用接口和行为
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Callable, Generator
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from core.llm_client import LLMClient


@dataclass
class Message:
    """消息类 - Agent间通信的基本单位"""

    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    receiver: str = ""
    content: str = ""
    msg_type: str = "task"  # task/result/question/approval
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "type": self.msg_type,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


@dataclass
class Task:
    """任务类 - 表示一个具体的工作任务"""

    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    assignee: str = ""
    status: str = "pending"  # pending/in_progress/completed/failed
    priority: int = 1
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    result: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Agent基类"""

    def __init__(
        self,
        name: str,
        role: str,
        description: str,
        system_prompt: str = "",
        llm_client: Optional[LLMClient] = None,
    ):
        self.name = name
        self.role = role
        self.description = description
        self.system_prompt = system_prompt
        self.id = f"{role}_{name}"
        self.messages: List[Message] = []
        self.tasks: List[Task] = []
        self.llm_client = llm_client

    @abstractmethod
    def process_message(self, message: Message) -> Message:
        """处理接收到的消息"""
        pass

    @abstractmethod
    def create_response(self, input_text: str) -> str:
        """创建响应"""
        if self.llm_client is None:
            return "LLM client not initialized"

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": input_text},
        ]

        response = self.llm_client.chat(messages)
        return response.content

    def create_response_stream(
        self, input_text: str, on_chunk: Optional[Callable[[str], None]] = None
    ) -> Generator[str, None, None]:
        """流式创建响应

        Args:
            input_text: 输入文本
            on_chunk: 每个chunk的回调函数

        Yields:
            生成的文本片段
        """
        if self.llm_client is None:
            yield "LLM client not initialized"
            return

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": input_text},
        ]

        yield from self.llm_client.chat_stream(messages, on_chunk=on_chunk)

    def send_message(
        self, receiver: str, content: str, msg_type: str = "task"
    ) -> Message:
        """发送消息"""
        message = Message(
            sender=self.id, receiver=receiver, content=content, msg_type=msg_type
        )
        self.messages.append(message)
        return message

    def receive_message(self, message: Message) -> None:
        """接收消息"""
        self.messages.append(message)

    def add_task(self, task: Task) -> None:
        """添加任务"""
        self.tasks.append(task)

    def update_task_status(
        self, task_id: str, status: str, result: Optional[str] = None
    ) -> None:
        """更新任务状态"""
        for task in self.tasks:
            if task.task_id == task_id:
                task.status = status
                task.updated_at = datetime.now().isoformat()
                if result:
                    task.result = result
                break

    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        base_prompt = f"""你是{self.name}，{self.description}。

你的职责是：
1. {self.description}
2. 与团队其他成员协作
3. 按时完成任务并报告结果

请始终保持专业、清晰和高效。"""

        if self.system_prompt:
            base_prompt += f"\n\n{self.system_prompt}"

        return base_prompt

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name} role={self.role}>"
