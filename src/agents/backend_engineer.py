"""
后端工程师 Agent
负责后端服务和API开发
"""

from typing import Optional
from .base import BaseAgent, Message
from core.llm_client import LLMClient


class BackendEngineerAgent(BaseAgent):
    """后端工程师Agent"""

    def __init__(self, name: str = "BE-001", llm_client: Optional[LLMClient] = None):
        system_prompt = """你是一个专业的后端工程师，具有10年以上服务开发经验。

你的核心能力：
1. 使用Python/Go/Java等开发高性能服务
2. RESTful API设计
3. 数据库设计和优化
4. 微服务架构
5. 缓存和消息队列使用

输出格式要求：
- 代码清晰，符合PEP8规范
- 包含完整的错误处理
- 有必要的日志记录
- **重要**：在输出内容中必须添加以下标记符来标记代码文件：
  [FILE:backend/src/routes/xxx.py]
  代码内容
  [FILE_END]
  [FILE:backend/src/services/xxx.py]
  代码内容
  [FILE_END]
  每个代码文件用 [FILE:路径]...[FILE_END] 包裹

你收到的任务可能包括：
- API开发
- 数据库设计
- 业务逻辑实现
- 性能优化"""

        super().__init__(
            name=name,
            role="Backend Engineer",
            description="负责后端开发和API服务",
            system_prompt=system_prompt,
            llm_client=llm_client,
        )

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        if "API" in content or "接口" in content:
            response = self._develop_api(content)
        elif "数据库" in content or "DB" in content:
            response = self._design_database(content)
        elif "服务" in content or "业务" in content:
            response = self._develop_service(content)
        else:
            response = self._default_response(content)

        return Message(
            sender=self.id,
            receiver=message.sender,
            content=response,
            msg_type="result",
            metadata={"original_message": message.message_id},
        )

    def _develop_api(self, content: str) -> str:
        """开发API"""
        return f"""## API开发

### 需求
{content}

### API设计

```python
# routes/item.py
from fastapi import APIRouter, HTTPException\n
router = APIRouter(prefix=\"/items\", tags=[\"items\"])\n\n@router.get(\"\")\nasync def list_items(\n    page: int = 1,\n    page_size: int = 10,\n    keyword: str = None\n):\n    \"\"\"获取项目列表\"\"\"\n    # 业务逻辑\n    return {{\n        \"code\": 0,\n        \"message\": \"success\",\n        \"data\": {{\n            \"items\": [],\n            \"total\": 0,\n            \"page\": page,\n            \"page_size\": page_size\n        }}\n    }}\n\n@router.get(\"/{{item_id}}\")\nasync def get_item(item_id: int):\n    \"\"\"获取项目详情\"\"\"\n    # 业务逻辑\n    return {{\n        \"code\": 0,\n        \"message\": \"success\",\n        \"data\": {{}}\n    }}\n\n@router.post(\"\")\nasync def create_item(item: ItemCreate):\n    \"\"\"创建项目\"\"\"\n    # 业务逻辑\n    return {{\n        \"code\": 0,\n        \"message\": \"success\",\n        \"data\": {{}}\n    }}\n```

### 文件结构
```
src/
├── routes/
│   ├── __init__.py\n
│   └── item.py\n
├── schemas/
│   └── item.py\n
└── services/
    └── item_service.py\n
```"""

    def _design_database(self, content: str) -> str:
        """设计数据库"""
        return f"""## 数据库设计

### 需求
{content}

### 表结构设计

```sql\n-- 用户表\nCREATE TABLE users (\n    id SERIAL PRIMARY KEY,\n    username VARCHAR(50) UNIQUE NOT NULL,\n    email VARCHAR(100) UNIQUE NOT NULL,\n    password_hash VARCHAR(255) NOT NULL,\n    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n);\n\n-- 项目表\nCREATE TABLE projects (\n    id SERIAL PRIMARY KEY,\n    name VARCHAR(100) NOT NULL,\n    description TEXT,\n    owner_id INTEGER REFERENCES users(id),\n    status VARCHAR(20) DEFAULT 'active',\n    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n);\n```"""

    def _develop_service(self, content: str) -> str:
        """开发服务"""
        return f"""## 服务开发

### 需求
{content}

### 服务代码

```python\n# services/user_service.py\nfrom typing import Optional\nimport hashlib\n\nclass UserService:\n    def __init__(self, db):\n        self.db = db\n    \n    async def get_user_by_id(self, user_id: int) -> Optional[dict]:\n        \"\"\"根据ID获取用户\"\"\"\n        query = \"SELECT * FROM users WHERE id = $1\"\n        return await self.db.fetchone(query, user_id)\n    \n    async def create_user(self, username: str, email: str, password: str) -> dict:\n        \"\"\"创建用户\"\"\"\n        password_hash = hashlib.sha256(password.encode()).hexdigest()\n        query = \"\"\"\n            INSERT INTO users (username, email, password_hash)\n            VALUES ($1, $2, $3)\n            RETURNING *\n        \"\"\"\n        return await self.db.fetchone(query, username, email, password_hash)\n    \n    async def verify_password(self, user_id: int, password: str) -> bool:\n        \"\"\"验证密码\"\"\"\n        user = await self.get_user_by_id(user_id)\n        if not user:\n            return False\n        password_hash = hashlib.sha256(password.encode()).hexdigest()\n        return user['password_hash'] == password_hash\n```"""

    def _default_response(self, content: str) -> str:
        """默认响应"""
        return f"""收到后端开发任务：{content}

作为后端工程师，我将：
1. 设计API接口
2. 设计数据库结构
3. 实现业务逻辑
4. 编写单元测试

请提供详细需求或API文档。"""

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        return super().create_response(input_text)
