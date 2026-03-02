"""
任务管理器 (Task Manager)
负责任务创建、分配和跟踪
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid

from ..agents.base import Task


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class TaskPriority(Enum):
    """任务优先级枚举"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class TaskMetadata:
    """任务元数据"""
    project_id: str = ""
    module: str = ""  # frontend/backend/fullstack
    estimated_hours: float = 0.0
    actual_hours: float = 0.0
    dependencies: List[str] = field(default_factory=list)


class TaskManager:
    """任务管理器"""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.task_queue: List[str] = []  # 任务ID列表，按优先级排序
    
    def create_task(
        self,
        name: str,
        description: str,
        assignee: str = "",
        priority: int = 2,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Task:
        """创建新任务"""
        task = Task(
            task_id=str(uuid.uuid4()),
            name=name,
            description=description,
            assignee=assignee,
            priority=priority,
            status=TaskStatus.PENDING.value,
            metadata=metadata or {}
        )
        
        self.tasks[task.task_id] = task
        self._add_to_queue(task.task_id, priority)
        
        return task
    
    def _add_to_queue(self, task_id: str, priority: int) -> None:
        """将任务加入队列（按优先级排序）"""
        # 优先级越高，位置越靠前
        inserted = False
        for i, tid in enumerate(self.task_queue):
            if priority > self.tasks[tid].priority:
                self.task_queue.insert(i, task_id)
                inserted = True
                break
        
        if not inserted:
            self.task_queue.append(task_id)
    
    def assign_task(self, task_id: str, assignee: str) -> bool:
        """分配任务"""
        task = self.tasks.get(task_id)
        if task and task.status == TaskStatus.PENDING.value:
            task.assignee = assignee
            task.status = TaskStatus.IN_PROGRESS.value
            return True
        return False
    
    def complete_task(
        self,
        task_id: str,
        result: Optional[str] = None
    ) -> bool:
        """完成任务"""
        task = self.tasks.get(task_id)
        if task:
            task.status = TaskStatus.COMPLETED.value
            task.updated_at = datetime.now().isoformat()
            if result:
                task.result = result
            
            # 从队列中移除
            if task_id in self.task_queue:
                self.task_queue.remove(task_id)
            
            return True
        return False
    
    def fail_task(self, task_id: str, reason: str) -> bool:
        """标记任务失败"""
        task = self.tasks.get(task_id)
        if task:
            task.status = TaskStatus.FAILED.value
            task.updated_at = datetime.now().isoformat()
            task.metadata["failure_reason"] = reason
            
            # 从队列中移除
            if task_id in self.task_queue:
                self.task_queue.remove(task_id)
            
            return True
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """获取任务"""
        return self.tasks.get(task_id)
    
    def get_tasks_by_status(self, status: str) -> List[Task]:
        """按状态获取任务"""
        return [t for t in self.tasks.values() if t.status == status]
    
    def get_tasks_by_assignee(self, assignee: str) -> List[Task]:
        """按负责人获取任务"""
        return [t for t in self.tasks.values() if t.assignee == assignee]
    
    def get_pending_tasks(self) -> List[Task]:
        """获取待处理任务"""
        return [self.tasks[tid] for tid in self.task_queue if tid in self.tasks]
    
    def get_next_task(self) -> Optional[Task]:
        """获取下一个待处理任务"""
        if self.task_queue:
            task_id = self.task_queue[0]
            return self.tasks.get(task_id)
        return None
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """获取任务统计"""
        total = len(self.tasks)
        pending = len(self.get_tasks_by_status(TaskStatus.PENDING.value))
        in_progress = len(self.get_tasks_by_status(TaskStatus.IN_PROGRESS.value))
        completed = len(self.get_tasks_by_status(TaskStatus.COMPLETED.value))
        failed = len(self.get_tasks_by_status(TaskStatus.FAILED.value))
        
        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "failed": failed,
            "completion_rate": f"{(completed / total * 100):.2f}%" if total > 0 else "0%"
        }
    
    def create_tasks_from_workflow(
        self,
        workflow: Dict[str, Any]
    ) -> List[Task]:
        """从工作流定义创建任务"""
        created_tasks = []
        
        # 解析工作流，创建对应的任务
        for phase, phase_data in workflow.items():
            phase_tasks = phase_data.get("tasks", [])
            
            for task_def in phase_tasks:
                task = self.create_task(
                    name=task_def.get("name", ""),
                    description=task_def.get("description", ""),
                    assignee=task_def.get("assignee", ""),
                    priority=task_def.get("priority", 2),
                    metadata=task_def.get("metadata", {})
                )
                created_tasks.append(task)
        
        return created_tasks
    
    def clear(self) -> None:
        """清空所有任务"""
        self.tasks.clear()
        self.task_queue.clear()
    
    def __repr__(self) -> str:
        return f"<TaskManager tasks={len(self.tasks)} pending={len(self.task_queue)}>"
