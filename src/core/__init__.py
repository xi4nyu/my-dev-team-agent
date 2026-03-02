"""
Core模块
包含核心协调组件
"""

from .manager import ManagerCoordinator
from .project import Project
from .task_manager import TaskManager, TaskStatus, TaskPriority
from .communication import CommunicationHub, Conversation, MessageType

__all__ = [
    "ManagerCoordinator",
    "Project",
    "TaskManager",
    "TaskStatus",
    "TaskPriority",
    "CommunicationHub",
    "Conversation",
    "MessageType",
]
