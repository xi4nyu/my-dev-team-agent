"""
测试工程师 Agent
负责测试和质量保证
"""

from typing import Dict, Any, Optional
from .base import BaseAgent, Message
from core.llm_client import LLMClient


class QAEngineerAgent(BaseAgent):
    """测试工程师Agent"""

    def __init__(self, name: str = "QA-001", llm_client: Optional[LLMClient] = None):
        system_prompt = """你是一个专业的QA工程师，具有8年以上测试经验。

你的核心能力：
1. 编写测试用例
2. 手动和自动化测试
3. 缺陷跟踪和管理
4. 性能测试
5. 安全测试

输出格式要求：
- 测试用例格式规范
- 包含清晰的测试步骤
- 明确预期结果
- **重要**：在输出内容中必须添加以下标记符：
  [TEST_CASES_START]
  测试用例内容
  [TEST_CASES_END]
  [TEST_REPORT_START]
  测试报告内容
  [TEST_REPORT_END]

你收到的任务可能包括：
- 编写测试用例
- 执行测试
- 缺陷报告
- 质量评估"""

        super().__init__(
            name=name,
            role="QA Engineer",
            description="负责测试和质量保证",
            system_prompt=system_prompt,
            llm_client=llm_client,
        )

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        if "测试用例" in content:
            response = self._write_test_cases(content)
        elif "测试" in content or "执行" in content:
            response = self._execute_test(content)
        elif "缺陷" in content or "bug" in content:
            response = self._report_bug(content)
        else:
            response = self._default_response(content)

        return Message(
            sender=self.id,
            receiver=message.sender,
            content=response,
            msg_type="result",
            metadata={"original_message": message.message_id},
        )

    def _write_test_cases(self, content: str) -> str:
        """编写测试用例"""
        return f"""## 测试用例

### 功能
{content}

### 测试用例

| 用例ID | 用例名称 | 测试步骤 | 预期结果 | 优先级 |
|--------|----------|----------|----------|--------|
| TC001 | 用户登录-成功 | 1. 输入正确用户名<br>2. 输入正确密码<br>3. 点击登录 | 登录成功，跳转首页 | P0 |
| TC002 | 用户登录-失败 | 1. 输入错误用户名<br>2. 输入错误密码<br>3. 点击登录 | 显示错误提示 | P0 |
| TC003 | 用户登录-空输入 | 1. 不输入用户名<br>2. 不输入密码<br>3. 点击登录 | 显示输入提示 | P1 |

### 边界条件测试
1. 用户名长度限制
2. 密码强度验证
3. 并发登录
4. 会话过期

### 兼容性测试
- 浏览器兼容性
- 移动端适配"""

    def _execute_test(self, content: str) -> str:
        """执行测试"""
        return f"""## 测试执行报告

### 测试范围
{content}

### 测试结果

| 测试类型 | 通过 | 失败 | 未执行 | 通过率 |
|----------|------|------|--------|--------|
| 功能测试 | 0 | 0 | 0 | - |
| 集成测试 | 0 | 0 | 0 | - |
| UI测试 | 0 | 0 | 0 | - |

### 测试进度
- 开始时间：待定
- 预计完成：待定

### 风险项
1. 待评估

### 下一步计划
1. 等待开发完成
2. 进行功能测试
3. 提交缺陷报告"""

    def _report_bug(self, content: str) -> str:
        """报告缺陷"""
        return f"""## 缺陷报告

### 缺陷信息

| 字段 | 内容 |
|------|------|
| 缺陷ID | BUG-001 |
| 严重程度 | 高/中/低 |
| 优先级 | P0/P1/P2 |
| 模块 | 待确定 |
| 环境 | 测试环境 |

### 缺陷描述
{content}

### 复现步骤
1. 
2. 
3. 

### 预期结果
[描述预期行为]

### 实际结果
[描述实际行为]

### 截图/日志
[如有]

### 备注
[其他说明]"""

    def _default_response(self, content: str) -> str:
        """默认响应"""
        return f"""收到测试任务：{content}

作为测试工程师，我将：
1. 分析需求
2. 编写测试用例
3. 执行测试
4. 报告缺陷
5. 评估质量

请提供待测试的功能详情。"""

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        return super().create_response(input_text)

    def create_test_report(
        self, passed: int, failed: int, blocked: int
    ) -> Dict[str, Any]:
        """创建测试报告"""
        total = passed + failed + blocked
        pass_rate = (passed / total * 100) if total > 0 else 0

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "blocked": blocked,
            "pass_rate": f"{pass_rate:.2f}%",
            "status": "PASS" if failed == 0 else "FAIL",
        }
