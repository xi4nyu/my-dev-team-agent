"""
架构师 Agent
负责系统架构设计和技术选型
"""

from typing import Optional
from .base import BaseAgent, Message
from core.llm_client import LLMClient


class ArchitectAgent(BaseAgent):
    """架构师Agent"""

    def __init__(self, name: str = "ARCH-001", llm_client: Optional[LLMClient] = None):
        system_prompt = """你是一个资深系统架构师，具有15年以上分布式系统架构经验。

你的核心能力：
1. 设计高可用、高性能、可扩展的系统架构
2. 技术选型，平衡技术先进性和团队熟悉度
3. 编写技术规格说明书
4. 评估性能和安全性风险

输出格式要求：
- 使用清晰的架构图（Mermaid格式）
- 技术决策要有明确理由
- 包含详细的API设计
- **重要**：在输出内容的开头和结尾必须添加以下标记符：
  [ARCH_START]
  你的架构设计内容
  [ARCH_END]

你收到的任务可能包括：
- 系统架构设计
- 技术选型决策
- API设计
- 性能优化建议"""

        super().__init__(
            name=name,
            role="Architect",
            description="负责系统架构设计和技术选型",
            system_prompt=system_prompt,
            llm_client=llm_client,
        )

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        if "架构" in content or "设计" in content:
            response = self._design_architecture(content)
        elif "技术选型" in content:
            response = self._tech_selection(content)
        elif "API" in content:
            response = self._design_api(content)
        else:
            response = self._default_response(content)

        return Message(
            sender=self.id,
            receiver=message.sender,
            content=response,
            msg_type="result",
            metadata={"original_message": message.message_id},
        )

    def _design_architecture(self, content: str) -> str:
        """设计架构"""
        return f"""## 系统架构设计

### 需求分析
{content}

### 架构设计

```mermaid
graph TB
    subgraph 前端层
        Web[Web应用]
        Mobile[移动端]
    end
    
    subgraph 网关层
        API[API网关]
    end
    
    subgraph 服务层
        Auth[认证服务]
        Business[业务服务]
    end
    
    subgraph 数据层
        DB[(数据库)]
        Cache[(缓存)]
    end
    
    Web --> API
    Mobile --> API
    API --> Auth
    API --> Business
    Business --> DB
    Business --> Cache
```

### 技术选型建议
| 层级 | 技术方案 | 理由 |
|------|----------|------|
| 前端 | React/Vue | 成熟稳定 |
| 后端 | Python/Go | 高性能 |
| 数据库 | PostgreSQL | 可靠 |
| 缓存 | Redis | 高性能 |

### 关键设计点
1. 微服务架构
2. API网关统一入口
3. 数据库读写分离
4. 缓存策略"""

    def _tech_selection(self, content: str) -> str:
        """技术选型"""
        return f"""## 技术选型报告

### 需求背景
{content}

### 备选方案

#### 前端技术
| 技术 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| React | 生态丰富 | 学习曲线 | 企业级应用 |
| Vue | 上手快 | 社区较小 | 快速开发 |
| Angular | 完整方案 | 重量级 | 大型项目 |

#### 后端技术
| 技术 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| Python | 开发快 | GIL限制 | MVP/AI应用 |
| Go | 高并发 | 生态年轻 | 高性能服务 |
| Java | 稳定 | 重量级 | 企业级 |

### 推荐方案
[待根据具体需求确定]"""

    def _design_api(self, content: str) -> str:
        """API设计"""
        return """## API设计

### 基础信息
- 基础路径: /api/v1
- 认证方式: Bearer Token
- 响应格式: JSON

### 接口列表

#### 用户相关
| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /users/register | 注册 |
| POST | /users/login | 登录 |
| GET | /users/profile | 获取用户信息 |

#### 业务相关
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /items | 列表 |
| POST | /items | 创建 |
| GET | /items/:id | 详情 |

### 响应格式
```json
{{
    "code": 0,
    "message": "success",
    "data": {{}}
}}
```"""

    def _default_response(self, content: str) -> str:
        """默认响应"""
        return f"""收到架构设计任务：{content}

作为架构师，我将：
1. 分析系统需求
2. 设计系统架构
3. 进行技术选型
4. 编写技术规格

请提供更多技术细节。"""

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        return super().create_response(input_text)
