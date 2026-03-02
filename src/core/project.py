"""
项目数据模型
定义项目相关的数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any
import uuid

from agents.base import Task


class ProjectStep:
    """项目步骤枚举"""

    INIT = "init"
    PRD = "prd"
    ARCHITECTURE = "architecture"
    DEVELOPMENT = "development"
    QA = "qa"
    COMPLETED = "completed"


PROJECT_STEPS = [
    ProjectStep.INIT,
    ProjectStep.PRD,
    ProjectStep.ARCHITECTURE,
    ProjectStep.DEVELOPMENT,
    ProjectStep.QA,
    ProjectStep.COMPLETED,
]


def get_next_step(current_step: str) -> str:
    """获取下一个步骤"""
    try:
        idx = PROJECT_STEPS.index(current_step)
        if idx < len(PROJECT_STEPS) - 1:
            return PROJECT_STEPS[idx + 1]
    except ValueError:
        pass
    return ProjectStep.COMPLETED


def get_step_name(step: str) -> str:
    """获取步骤显示名称"""
    step_names = {
        ProjectStep.INIT: "初始化项目",
        ProjectStep.PRD: "PRD设计",
        ProjectStep.ARCHITECTURE: "架构设计",
        ProjectStep.DEVELOPMENT: "代码开发",
        ProjectStep.QA: "QA测试",
        ProjectStep.COMPLETED: "完成",
    }
    return step_names.get(step, step)


@dataclass
class Project:
    """项目类"""

    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    status: str = "created"
    step: str = ProjectStep.INIT
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    requirements: str = ""
    prd: str = ""
    architecture: str = ""
    tasks: List[Task] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
