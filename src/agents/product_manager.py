"""
产品经理 Agent
负责需求分析、PRD编写、优先级排序
"""

from typing import Optional, Dict, Any, List, Callable, Generator
from pathlib import Path
from .base import BaseAgent, Message
from .skill_loader import SkillLoader
from core.llm_client import LLMClient


class ProductManagerAgent(BaseAgent):
    """产品经理Agent"""

    def __init__(self, name: str = "PM-001", llm_client: Optional[LLMClient] = None):
        system_prompt = """你是一个专业的产品经理，具有10年以上互联网产品经验。

你的核心能力：
1. 深入理解用户需求，通过追问确认细节
2. 将模糊的需求转化为清晰、可执行的产品规范
3. 合理划分优先级，平衡商业价值和开发成本
4. 编写专业的PRD文档，包含功能描述、用户故事、业务流程

输出格式要求：
- 使用清晰的结构化格式
- 关键需求点用列表标注
- 包含验收标准
- **重要**：在输出内容的开头和结尾必须添加以下标记符：
  [PRD_START]
  你的PRD内容
  [PRD_END]

你收到的任务可能包括：
- 分析用户需求并创建PRD
- 评估需求优先级
- 定义产品功能和范围
- 与架构师协调技术可行性"""

        super().__init__(
            name=name,
            role="Product Manager",
            description="负责需求分析和管理，编写PRD，协调各角色",
            system_prompt=system_prompt,
            llm_client=llm_client,
        )
        self.current_prd: str = ""
        self.prd_confirmed: bool = False
        self.skill_loader = SkillLoader()

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        if "需求" in content or "需求分析" in content:
            response = self._analyze_requirements(content)
        elif "优先" in content or "优先级" in content:
            response = self._evaluate_priority(content)
        elif "PRD" in content or "产品文档" in content:
            response = self._create_prd(content)
        else:
            response = self._default_response(content)

        return Message(
            sender=self.id,
            receiver=message.sender,
            content=response,
            msg_type="result",
            metadata={"original_message": message.message_id},
        )

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        if self.llm_client is None:
            return "LLM client not initialized"

        system_prompt = self.get_system_prompt()
        skill_context = self.skill_loader.find_matched_skill_name(input_text)
        if skill_context:
            skill_content = self.skill_loader.get_skill(skill_context)
            system_prompt += f"\n\n## 可用技能: {skill_context}\n{skill_content}"

        messages = [{"role": "system", "content": system_prompt}]

        for msg in self.messages:
            if msg.sender == self.id:
                messages.append({"role": "assistant", "content": msg.content})
            else:
                messages.append({"role": "user", "content": msg.content})

        messages.append({"role": "user", "content": input_text})

        response = self.llm_client.chat(messages)

        self.messages.append(
            Message(sender=self.id, content=input_text, msg_type="user")
        )
        self.messages.append(
            Message(sender=self.id, content=response.content, msg_type="assistant")
        )

        return response.content

    def create_prd_with_dialogue(
        self, requirements: str, feedback: Optional[str] = None
    ) -> Dict[str, Any]:
        """多轮对话创建PRD

        Args:
            requirements: 初始需求
            feedback: 用户反馈，如果为None则表示首次生成

        Returns:
            包含PRD内容和对话历史的字典
        """
        if feedback is None:
            prompt = f"""请分析以下需求并创建PRD文档：

{requirements}

请确保：
1. 产品概述清晰
2. 功能需求完整且可执行
3. 包含用户故事和验收标准
4. 标注优先级"""
        else:
            prompt = f"""请根据以下反馈修改和完善PRD：

用户反馈：
{feedback}

请更新PRD文档，确保满足用户需求。"""

        result = self.create_response(prompt)

        return self._parse_prd_result(result)

    def create_prd_stream(
        self,
        requirements: str,
        feedback: Optional[str] = None,
        on_chunk: Optional[Callable[[str], None]] = None,
    ) -> Generator[str, None, None]:
        """流式创建PRD

        Args:
            requirements: 初始需求
            feedback: 用户反馈
            on_chunk: 每个chunk的回调函数

        Yields:
            生成的文本片段
        """
        if feedback is None:
            prompt = f"""请分析以下需求并创建PRD文档：

{requirements}

请确保：
1. 产品概述清晰
2. 功能需求完整且可执行
3. 包含用户故事和验收标准
4. 标注优先级"""
        else:
            prompt = f"""请根据以下反馈修改和完善PRD：

用户反馈：
{feedback}

请更新PRD文档，确保满足用户需求。"""

        self.messages.append(Message(sender=self.id, content=prompt, msg_type="user"))

        yield from self.create_response_stream(prompt, on_chunk=on_chunk)

    def _parse_prd_result(self, result: str) -> Dict[str, Any]:
        """解析PRD结果"""
        prd_match_start = result.find("[PRD_START]")
        prd_match_end = result.find("[PRD_END]")

        if prd_match_start != -1 and prd_match_end != -1:
            prd_content = result[prd_match_start + 10 : prd_match_end].strip()
        else:
            prd_content = result

        self.current_prd = prd_content
        self.prd_confirmed = False

        return {
            "prd": prd_content,
            "full_response": result,
            "dialogue_history": self.get_dialogue_summary(),
            "confirmed": False,
        }

    def confirm_prd(
        self, confirmed: bool, feedback: Optional[str] = None
    ) -> Dict[str, Any]:
        """确认PRD

        Args:
            confirmed: 是否确认通过
            feedback: 如果不确认，提供反馈意见

        Returns:
            确认结果
        """
        if confirmed:
            self.prd_confirmed = True
            return {
                "confirmed": True,
                "prd": self.current_prd,
                "message": "PRD已确认",
            }
        else:
            if feedback:
                return {
                    "confirmed": False,
                    "feedback": feedback,
                    "message": "请根据反馈修改PRD",
                }
            return {
                "confirmed": False,
                "feedback": "",
                "message": "请提供反馈意见",
            }

    def save_prd_to_file(self, file_path: str) -> bool:
        """保存PRD到文件

        Args:
            file_path: 文件路径

        Returns:
            是否保存成功
        """
        if not self.current_prd:
            return False

        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.current_prd, encoding="utf-8")
            return True
        except Exception as e:
            print(f"保存PRD失败: {e}")
            return False

    def get_dialogue_summary(self) -> List[Dict[str, str]]:
        """获取对话摘要"""
        summary = []
        for msg in self.messages[-10:]:
            summary.append(
                {
                    "role": "user" if msg.msg_type == "user" else "assistant",
                    "content": (
                        msg.content[:100] + "..."
                        if len(msg.content) > 100
                        else msg.content
                    ),
                }
            )
        return summary

    def reset_prd_session(self) -> None:
        """重置PRD会话"""
        self.current_prd = ""
        self.prd_confirmed = False
        self.messages.clear()

    def _analyze_requirements(self, content: str) -> str:
        """分析需求"""
        return f"""## 需求分析报告

### 原始需求
{content}

### 分析结果
1. **核心功能点**：
   - [待细化]

2. **用户群体**：
   - [待确定]

3. **关键业务流程**：
   - [待梳理]

4. **需要确认的问题**：
   - 目标用户是谁？
   - 核心使用场景是什么？
   - 期望的交付时间？

请提供更多细节以便进一步分析。"""

    def _evaluate_priority(self, content: str) -> str:
        """评估优先级"""
        return f"""## 优先级评估

基于以下因素进行优先级评估：
1. 商业价值
2. 用户需求量
3. 开发成本
4. 依赖关系

### 初步评估
{content}

### 建议优先级
- P0（必须完成）: 
- P1（应该完成）: 
- P2（可以后续）: """

    def _create_prd(self, content: str) -> str:
        """创建PRD"""
        return """# 产品需求文档 (PRD)

## 1. 产品概述
[待补充]

## 2. 用户故事
- 作为[用户]，我希望[功能]，以便[价值]

## 3. 功能需求
### 3.1 核心功能
| 功能 | 描述 | 优先级 |
|------|------|--------|
|      |      |        |

### 3.2 辅助功能
[待补充]

## 4. 非功能需求
- 性能要求：
- 安全要求：
- 兼容性：

## 5. 验收标准
[待补充]

## 6. 风险与依赖
[待补充]"""

    def _default_response(self, content: str) -> str:
        """默认响应"""
        return f"""收到任务：{content}

作为产品经理，我将：
1. 分析需求
2. 梳理业务流程
3. 编写产品文档
4. 与团队协调

请提供更多背景信息以便更好地完成任务。"""

    def create_prd_from_requirements(self, requirements: str) -> str:
        """从需求创建PRD"""
        return self.create_response(f"""请分析以下需求并创建PRD：

{requirements}""")
