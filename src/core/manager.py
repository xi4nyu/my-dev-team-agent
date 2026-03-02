"""
团队协调器 (Manager Coordinator)
负责协调各Agent之间的工作流程
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from ..agents.base import BaseAgent, Message, Task
from ..agents import (
    ProductManagerAgent,
    ArchitectAgent,
    FrontendEngineerAgent,
    BackendEngineerAgent,
    QAEngineerAgent,
)


@dataclass
class Project:
    """项目类"""
    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    status: str = "created"  # created/planning/developing/testing/completed
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    requirements: str = ""
    prd: str = ""
    architecture: str = ""
    tasks: List[Task] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ManagerCoordinator:
    """团队协调器 - 核心协调类"""
    
    def __init__(self):
        # 初始化所有Agent
        self.agents: Dict[str, BaseAgent] = {
            "product_manager": ProductManagerAgent(),
            "architect": ArchitectAgent(),
            "frontend_engineer": FrontendEngineerAgent(),
            "backend_engineer": BackendEngineerAgent(),
            "qa_engineer": QAEngineerAgent(),
        }
        
        # 当前项目
        self.current_project: Optional[Project] = None
        
        # 消息历史
        self.message_history: List[Message] = []
    
    def create_project(self, name: str, description: str) -> Project:
        """创建新项目"""
        project = Project(
            name=name,
            description=description
        )
        self.current_project = project
        return project
    
    def get_agent(self, agent_type: str) -> Optional[BaseAgent]:
        """获取指定类型的Agent"""
        return self.agents.get(agent_type)
    
    def process_user_request(self, request: str) -> Dict[str, Any]:
        """
        处理用户请求，协调整个团队完成开发任务
        
        工作流程:
        1. 产品经理分析需求
        2. 架构师设计架构
        3. 前端/后端并行开发
        4. QA测试
        """
        if not self.current_project:
            self.create_project("新项目", request)
        
        self.current_project.requirements = request
        
        results = {}
        
        # Step 1: 产品经理分析需求
        pm = self.agents["product_manager"]
        pm_result = pm.create_response(f"分析以下需求并创建PRD: {request}")
        results["product_manager"] = pm_result
        self.current_project.prd = pm_result
        
        # Step 2: 架构师设计架构
        arch = self.agents["architect"]
        arch_result = arch.create_response(f"基于以下需求设计系统架构: {request}")
        results["architect"] = arch_result
        self.current_project.architecture = arch_result
        
        # Step 3: 前端和后端并行开发
        fe = self.agents["frontend_engineer"]
        be = self.agents["backend_engineer"]
        
        fe_result = fe.create_response(f"根据架构设计开发前端: {self.current_project.architecture}")
        be_result = be.create_response(f"根据架构设计开发后端: {self.current_project.architecture}")
        
        results["frontend_engineer"] = fe_result
        results["backend_engineer"] = be_result
        
        # Step 4: QA测试
        qa = self.agents["qa_engineer"]
        qa_result = qa.create_response(
            f"为以下功能编写测试用例并执行测试:\n前端: {fe_result}\n后端: {be_result}"
        )
        results["qa_engineer"] = qa_result
        
        # 更新项目状态
        self.current_project.status = "completed"
        self.current_project.updated_at = datetime.now().isoformat()
        
        return results
    
    def assign_task(
        self,
        agent_type: str,
        task: Task
    ) -> bool:
        """分配任务给指定Agent"""
        agent = self.agents.get(agent_type)
        if agent:
            agent.add_task(task)
            return True
        return False
    
    def send_message(
        self,
        from_agent: str,
        to_agent: str,
        content: str,
        msg_type: str = "task"
    ) -> Optional[Message]:
        """Agent间发送消息"""
        from_agent_obj = self.agents.get(from_agent)
        to_agent_obj = self.agents.get(to_agent)
        
        if from_agent_obj and to_agent_obj:
            message = from_agent_obj.send_message(to_agent, content, msg_type)
            to_agent_obj.receive_message(message)
            self.message_history.append(message)
            return message
        return None
    
    def get_project_status(self) -> Dict[str, Any]:
        """获取项目状态"""
        if not self.current_project:
            return {"status": "no_project"}
        
        return {
            "project_id": self.current_project.project_id,
            "name": self.current_project.name,
            "status": self.current_project.status,
            "created_at": self.current_project.created_at,
            "updated_at": self.current_project.updated_at,
            "agents_status": {
                agent_type: {
                    "name": agent.name,
                    "tasks_count": len(agent.tasks),
                    "messages_count": len(agent.messages)
                }
                for agent_type, agent in self.agents.items()
            }
        }
    
    def reset(self) -> None:
        """重置协调器状态"""
        self.current_project = None
        self.message_history = []
        for agent in self.agents.values():
            agent.messages.clear()
            agent.tasks.clear()
    
    def __repr__(self) -> str:
        return f"<ManagerCoordinator agents={len(self.agents)} project={self.current_project}>"
