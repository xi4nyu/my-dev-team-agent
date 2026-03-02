"""
Agents模块
包含所有专业角色的Agent实现
"""
from .base import BaseAgent, Message, Task
from .product_manager import ProductManagerAgent
from .architect import ArchitectAgent
from .frontend_engineer import FrontendEngineerAgent
from .backend_engineer import BackendEngineerAgent
from .qa_engineer import QAEngineerAgent

__all__ = [
    "BaseAgent",
    "Message",
    "Task",
    "ProductManagerAgent",
    "ArchitectAgent",
    "FrontendEngineerAgent",
    "BackendEngineerAgent",
    "QAEngineerAgent",
]


def create_agent(agent_type: str, name: str = None) -> BaseAgent:
    """
    工厂函数：创建指定类型的Agent
    
    Args:
        agent_type: Agent类型 (product_manager, architect, frontend_engineer, backend_engineer, qa_engineer)
        name: Agent名称，可选
    
    Returns:
        对应类型的Agent实例
    """
    agents = {
        "product_manager": ProductManagerAgent,
        "architect": ArchitectAgent,
        "frontend_engineer": FrontendEngineerAgent,
        "backend_engineer": BackendEngineerAgent,
        "qa_engineer": QAEngineerAgent,
    }
    
    if agent_type not in agents:
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    return agents[agent_type](name=name)


def get_all_agent_types() -> list:
    """获取所有可用的Agent类型"""
    return [
        "product_manager",
        "architect", 
        "frontend_engineer",
        "backend_engineer",
        "qa_engineer",
    ]
