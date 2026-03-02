"""
产品经理 Agent
负责需求分析、PRD编写、优先级排序
"""

from typing import Optional
from .base import BaseAgent, Message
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

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        # 分析需求
        if "需求" in content or "需求分析" in content:
            response = self._analyze_requirements(content)
        # 优先级评估
        elif "优先" in content or "优先级" in content:
            response = self._evaluate_priority(content)
        # 创建PRD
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

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        return super().create_response(input_text)

    def create_prd_from_requirements(self, requirements: str) -> str:
        """从需求创建PRD"""
        return f"""# 产品需求文档 (PRD)

## 1. 产品概述
基于以下需求：{requirements}

## 2. 功能列表
- 待梳理

## 3. 优先级
- 待评估"""
