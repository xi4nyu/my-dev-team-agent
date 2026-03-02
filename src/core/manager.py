"""
团队协调器 (Manager Coordinator)
负责协调各Agent之间的工作流程
"""

import re
import time
from typing import Dict, List, Optional, Any
from datetime import datetime

from agents.base import BaseAgent, Message, Task
from agents import (
    ProductManagerAgent,
    ArchitectAgent,
    FrontendEngineerAgent,
    BackendEngineerAgent,
    QAEngineerAgent,
)
from config.settings import get_config
from storage.project_store import get_store
from core.llm_client import create_llm_client
from core.project import (
    Project,
    ProjectStep,
    get_step_name,
    PROJECT_STEPS,
)


class ManagerCoordinator:
    """团队协调器 - 核心协调类"""

    def __init__(self):
        config = get_config()
        llm_client = create_llm_client(config.llm)

        self.agents: Dict[str, BaseAgent] = {
            "product_manager": ProductManagerAgent(llm_client=llm_client),
            "architect": ArchitectAgent(llm_client=llm_client),
            "frontend_engineer": FrontendEngineerAgent(llm_client=llm_client),
            "backend_engineer": BackendEngineerAgent(llm_client=llm_client),
            "qa_engineer": QAEngineerAgent(llm_client=llm_client),
        }

        self.current_project: Optional[Project] = None

        self.message_history: List[Message] = []

    def create_project(self, name: str, description: str) -> Project:
        """创建新项目"""
        project = Project(name=name, description=description)
        self.current_project = project
        return project

    def get_agent(self, agent_type: str) -> Optional[BaseAgent]:
        """获取指定类型的Agent"""
        return self.agents.get(agent_type)

    def process_user_request(self, request: str) -> Dict[str, Any]:
        """
        处理用户请求，协调整个团队完成开发任务（完整流程）
        """
        step_timings = {}

        # Step 1: 初始化项目
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [Step 1/5] 初始化项目...")
        step_start = time.time()
        if not self.current_project:
            self.create_project("新项目", request)
        self.current_project.requirements = request
        results = {}
        step_timings["step_1_init"] = time.time() - step_start
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 耗时: {step_timings['step_1_init']:.2f}秒")

        # Step 2: PRD设计
        result = self.step_create_prd(request)
        results["product_manager"] = result
        step_timings["step_2_pm"] = result.get("_duration", 0)

        # Step 3: 架构设计
        result = self.step_design_architecture()
        results["architect"] = result
        step_timings["step_3_architect"] = result.get("_duration", 0)

        # Step 4: 代码开发
        result = self.step_develop_code()
        results["frontend_engineer"] = result.get("frontend", "")
        results["backend_engineer"] = result.get("backend", "")
        step_timings["step_4_dev"] = result.get("_duration", 0)

        # Step 5: QA测试
        result = self.step_qa_test(
            results.get("frontend_engineer", ""), results.get("backend_engineer", "")
        )
        results["qa_engineer"] = result
        step_timings["step_5_qa"] = result.get("_duration", 0)

        # 保存
        self._save_project(step_timings)

        return results

    def step_init(self, request: str) -> Dict[str, Any]:
        """步骤1: 初始化项目"""
        step_timings = {}
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [{get_step_name(ProjectStep.INIT)}] 初始化项目...")
        step_start = time.time()

        if not self.current_project:
            self.create_project("新项目", request)
        self.current_project.requirements = request

        step_timings["duration"] = time.time() - step_start
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 耗时: {step_timings['duration']:.2f}秒")
        print(f"[{current_time}]   -> 项目ID: {self.current_project.project_id}")
        return step_timings

    def step_create_prd(self, request: str) -> Dict[str, Any]:
        """步骤2: 产品经理创建PRD"""
        step_timings = {}
        current_time = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{current_time}] [{get_step_name(ProjectStep.PRD)}] 产品经理分析需求并创建PRD..."
        )
        step_start = time.time()

        pm = self.agents["product_manager"]
        pm_result = pm.create_response(f"分析以下需求并创建PRD: {request}")
        self.current_project.prd = pm_result

        step_timings["duration"] = time.time() - step_start
        step_timings["result"] = pm_result
        step_timings["_duration"] = step_timings["duration"]

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> PRD生成完成，长度: {len(pm_result)} 字符")
        print(f"[{current_time}]   -> 耗时: {step_timings['duration']:.2f}秒")

        self.current_project.step = ProjectStep.PRD
        self._auto_save()
        return step_timings

    def step_design_architecture(self) -> Dict[str, Any]:
        """步骤3: 架构师设计系统架构"""
        step_timings = {}
        current_time = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{current_time}] [{get_step_name(ProjectStep.ARCHITECTURE)}] 架构师设计系统架构..."
        )
        step_start = time.time()

        arch = self.agents["architect"]
        arch_result = arch.create_response(
            f"基于以下需求设计系统架构: {self.current_project.requirements}"
        )
        self.current_project.architecture = arch_result

        step_timings["duration"] = time.time() - step_start
        step_timings["result"] = arch_result
        step_timings["_duration"] = step_timings["duration"]

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 架构设计完成，长度: {len(arch_result)} 字符")
        print(f"[{current_time}]   -> 耗时: {step_timings['duration']:.2f}秒")

        self.current_project.step = ProjectStep.ARCHITECTURE
        self._auto_save()
        return step_timings

    def step_develop_code(self) -> Dict[str, Any]:
        """步骤4: 前端/后端工程师开发代码"""
        step_timings = {}
        current_time = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{current_time}] [{get_step_name(ProjectStep.DEVELOPMENT)}] 前端/后端工程师开发代码..."
        )
        step_start = time.time()

        fe = self.agents["frontend_engineer"]
        be = self.agents["backend_engineer"]

        print("  -> 前端开发中...")
        fe_start = time.time()
        fe_result = fe.create_response(
            f"根据架构设计开发前端: {self.current_project.architecture}"
        )
        fe_duration = time.time() - fe_start
        print(f"     前端代码生成完成，长度: {len(fe_result)} 字符")
        print(f"     -> 前端耗时: {fe_duration:.2f}秒")

        print("  -> 后端开发中...")
        be_start = time.time()
        be_result = be.create_response(
            f"根据架构设计开发后端: {self.current_project.architecture}"
        )
        be_duration = time.time() - be_start
        print(f"     后端代码生成完成，长度: {len(be_result)} 字符")
        print(f"     -> 后端耗时: {be_duration:.2f}秒")

        self.current_project.metadata["frontend_code"] = fe_result
        self.current_project.metadata["backend_code"] = be_result

        step_timings["duration"] = time.time() - step_start
        step_timings["frontend"] = fe_result
        step_timings["backend"] = be_result
        step_timings["frontend_duration"] = fe_duration
        step_timings["backend_duration"] = be_duration
        step_timings["_duration"] = step_timings["duration"]

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 耗时: {step_timings['duration']:.2f}秒")

        self.current_project.step = ProjectStep.DEVELOPMENT
        self._auto_save()
        return step_timings

    def step_qa_test(
        self, frontend_code: str = "", backend_code: str = ""
    ) -> Dict[str, Any]:
        """步骤5: QA工程师编写测试用例和报告"""
        step_timings = {}
        current_time = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{current_time}] [{get_step_name(ProjectStep.QA)}] QA工程师编写测试用例和报告..."
        )
        step_start = time.time()

        if not frontend_code:
            frontend_code = self.current_project.metadata.get("frontend_code", "")
        if not backend_code:
            backend_code = self.current_project.metadata.get("backend_code", "")

        qa = self.agents["qa_engineer"]
        qa_result = qa.create_response(
            f"为以下功能编写测试用例并执行测试:\n前端: {frontend_code}\n后端: {backend_code}"
        )

        test_cases_match = re.search(
            r"\[TEST_CASES_START\](.*?)\[TEST_CASES_END\]", qa_result, re.DOTALL
        )
        test_report_match = re.search(
            r"\[TEST_REPORT_START\](.*?)\[TEST_REPORT_END\]", qa_result, re.DOTALL
        )
        if test_cases_match:
            self.current_project.metadata["test_cases"] = test_cases_match.group(
                1
            ).strip()
            print("  -> 测试用例提取完成")
        if test_report_match:
            self.current_project.metadata["test_report"] = test_report_match.group(
                1
            ).strip()
            print("  -> 测试报告提取完成")

        step_timings["duration"] = time.time() - step_start
        step_timings["result"] = qa_result
        step_timings["_duration"] = step_timings["duration"]

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 耗时: {step_timings['duration']:.2f}秒")

        self.current_project.step = ProjectStep.QA
        self._auto_save()
        return step_timings

    def execute_step(self, step_name: str) -> Dict[str, Any]:
        """执行指定步骤"""
        if not self.current_project:
            return {"error": "No project initialized"}

        step_map = {
            ProjectStep.INIT: ("step_init", self.current_project.requirements),
            ProjectStep.PRD: ("step_create_prd", self.current_project.requirements),
            ProjectStep.ARCHITECTURE: ("step_design_architecture", None),
            ProjectStep.DEVELOPMENT: ("step_develop_code", None),
            ProjectStep.QA: ("step_qa_test", None),
        }

        if step_name not in step_map:
            return {"error": f"Unknown step: {step_name}"}

        method_name, arg = step_map[step_name]
        method = getattr(self, method_name)

        if arg is not None:
            return method(arg)
        return method()

    def get_current_step(self) -> str:
        """获取当前步骤"""
        if self.current_project:
            return self.current_project.step
        return ProjectStep.INIT

    def can_execute_step(self, step_name: str) -> bool:
        """检查是否可以执行指定步骤"""
        if not self.current_project:
            return step_name == ProjectStep.INIT

        current = self.get_current_step()
        try:
            current_idx = PROJECT_STEPS.index(current)
            target_idx = PROJECT_STEPS.index(step_name)
            return target_idx == current_idx + 1
        except ValueError:
            return False

    def _auto_save(self) -> None:
        """自动保存项目"""
        store = get_store()
        store.save_project(self.current_project)

    def _save_project(self, step_timings: Dict[str, float]) -> None:
        """保存项目"""
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [保存] 更新项目状态...")
        step_start = time.time()
        self.current_project.status = "completed"
        self.current_project.step = ProjectStep.COMPLETED
        self.current_project.updated_at = datetime.now().isoformat()
        step_timings["save_status"] = time.time() - step_start
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 耗时: {step_timings['save_status']:.2f}秒")

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [保存] 保存项目到存储...")
        step_start = time.time()
        store = get_store()
        store.save_project(self.current_project)
        step_timings["save_project"] = time.time() - step_start
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}]   -> 项目已保存到: data/projects.json")
        print(f"[{current_time}]   -> 耗时: {step_timings['save_project']:.2f}秒")

        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [保存] 输出项目产物到文件...")
        step_start = time.time()
        store.output_project_artifacts(self.current_project)
        step_timings["output_artifacts"] = time.time() - step_start
        current_time = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{current_time}]   -> 产物目录: data/{self.current_project.project_id}/"
        )
        print(f"[{current_time}]   -> 耗时: {step_timings['output_artifacts']:.2f}秒")

        total_time = sum(step_timings.values())
        current_time = datetime.now().strftime("%H:%M:%S")
        print(f"[{current_time}] [完成] 所有步骤执行完毕!")
        print(f"[{current_time}]   -> 总耗时: {total_time:.2f}秒")

    def assign_task(self, agent_type: str, task: Task) -> bool:
        """分配任务给指定Agent"""
        agent = self.agents.get(agent_type)
        if agent:
            agent.add_task(task)
            return True
        return False

    def send_message(
        self, from_agent: str, to_agent: str, content: str, msg_type: str = "task"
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
                    "messages_count": len(agent.messages),
                }
                for agent_type, agent in self.agents.items()
            },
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
