"""
通信中心 (Communication Hub)
负责Agent间的消息传递和通信管理
"""
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import threading

from ..agents.base import Message


class MessageType(Enum):
    """消息类型枚举"""
    TASK = "task"           # 任务分配
    RESULT = "result"       # 结果返回
    QUESTION = "question"   # 询问
    APPROVAL = "approval"   # 审批
    NOTIFICATION = "notification"  # 通知
    BROADCAST = "broadcast" # 广播


class MessageStatus(Enum):
    """消息状态"""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"


@dataclass
class Conversation:
    """会话类 - 管理Agent间的对话"""
    conversation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    participants: List[str] = field(default_factory=list)
    messages: List[Message] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    status: str = "active"  # active/closed


class CommunicationHub:
    """通信中心 - 消息传递中枢"""
    
    def __init__(self):
        self.messages: Dict[str, Message] = {}
        self.conversations: Dict[str, Conversation] = {}
        
        # 消息回调 - 用于异步处理
        self._callbacks: Dict[str, List[Callable]] = {
            "task": [],
            "result": [],
            "question": [],
            "approval": [],
            "notification": [],
            "broadcast": []
        }
        
        # 消息队列（用于异步处理）
        self._message_queue: List[Message] = []
        self._lock = threading.Lock()
    
    def send_message(
        self,
        sender: str,
        receiver: str,
        content: str,
        msg_type: str = "task",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Message:
        """发送消息"""
        message = Message(
            message_id=str(uuid.uuid4()),
            sender=sender,
            receiver=receiver,
            content=content,
            msg_type=msg_type,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        self.messages[message.message_id] = message
        
        # 触发回调
        self._trigger_callbacks(msg_type, message)
        
        return message
    
    def broadcast(
        self,
        sender: str,
        receivers: List[str],
        content: str,
        msg_type: str = "notification",
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Message]:
        """广播消息"""
        messages = []
        for receiver in receivers:
            msg = self.send_message(
                sender=sender,
                receiver=receiver,
                content=content,
                msg_type=msg_type,
                metadata=metadata
            )
            messages.append(msg)
        return messages
    
    def create_conversation(
        self,
        participants: List[str]
    ) -> Conversation:
        """创建会话"""
        conversation = Conversation(
            participants=participants
        )
        self.conversations[conversation.conversation_id] = conversation
        return conversation
    
    def add_message_to_conversation(
        self,
        conversation_id: str,
        message: Message
    ) -> bool:
        """将消息加入会话"""
        conversation = self.conversations.get(conversation_id)
        if conversation:
            conversation.messages.append(message)
            conversation.updated_at = datetime.now().isoformat()
            return True
        return False
    
    def get_messages_between(
        self,
        agent_a: str,
        agent_b: str
    ) -> List[Message]:
        """获取两个Agent之间的消息"""
        messages = []
        for msg in self.messages.values():
            if (msg.sender == agent_a and msg.receiver == agent_b) or \
               (msg.sender == agent_b and msg.receiver == agent_a):
                messages.append(msg)
        
        # 按时间排序
        messages.sort(key=lambda m: m.timestamp)
        return messages
    
    def get_messages_for_agent(
        self,
        agent_id: str
    ) -> List[Message]:
        """获取发送给某Agent的所有消息"""
        messages = [
            msg for msg in self.messages.values()
            if msg.receiver == agent_id
        ]
        messages.sort(key=lambda m: m.timestamp)
        return messages
    
    def register_callback(
        self,
        msg_type: str,
        callback: Callable[[Message], None]
    ) -> None:
        """注册消息回调"""
        if msg_type in self._callbacks:
            self._callbacks[msg_type].append(callback)
    
    def _trigger_callbacks(
        self,
        msg_type: str,
        message: Message
    ) -> None:
        """触发消息回调"""
        callbacks = self._callbacks.get(msg_type, [])
        for callback in callbacks:
            try:
                callback(message)
            except Exception as e:
                print(f"Callback error: {e}")
    
    def get_message_statistics(self) -> Dict[str, Any]:
        """获取消息统计"""
        total = len(self.messages)
        
        by_type = {}
        for msg in self.messages.values():
            msg_type = msg.msg_type
            by_type[msg_type] = by_type.get(msg_type, 0) + 1
        
        return {
            "total_messages": total,
            "by_type": by_type,
            "conversations": len(self.conversations)
        }
    
    def clear_messages(self, before: Optional[str] = None) -> int:
        """清理消息"""
        if before:
            # 清理指定时间之前的消息
            count = 0
            to_remove = []
            for msg_id, msg in self.messages.items():
                if msg.timestamp < before:
                    to_remove.append(msg_id)
            
            for msg_id in to_remove:
                del self.messages[msg_id]
                count += 1
            return count
        else:
            # 清理所有消息
            count = len(self.messages)
            self.messages.clear()
            return count
    
    def __repr__(self) -> str:
        return f"<CommunicationHub messages={len(self.messages)} conversations={len(self.conversations)}>"
