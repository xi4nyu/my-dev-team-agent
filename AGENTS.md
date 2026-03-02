# AGENTS.md - MyClaw 开发团队 Agent 指南

## 项目概述

MyClaw 是一个开发团队 AI Agent 系统，包含产品经理、架构师、前端工程师、后端工程师、测试工程师等角色，协同完成软件开发任务。

## 开发环境

```bash
# 创建虚拟环境
uv venv

# 激活虚拟环境
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate     # Windows

# 安装依赖
uv pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple
```

## 命令

### 运行测试

```bash
# 运行所有测试
uv run pytest

# 运行指定测试文件
uv run pytest tests/test_manager.py

# 运行单个测试函数
uv run pytest tests/test_manager.py::TestManager::test_create_project

# 运行单个测试类
uv run pytest tests/test_manager.py::TestManager

# 带详细输出
uv run pytest -v

# 显示打印输出
uv run pytest -s
```

### 代码格式化和检查

```bash
# 代码格式化 (Black)
uv run black src/

# 检查代码风格 (Ruff)
uv run ruff check src/

# 类型检查 (MyPy)
uv run mypy src/

# 完整检查 (格式化 + Lint + 类型)
uv run black src/ && uv run ruff check src/ && uv run mypy src/
```

### 运行应用

```bash
# 普通模式
uv run src/main.py

# 交互模式
uv run src/main.py --interactive
# 或
uv run src/main.py -i
```

## 代码规范

### 文件结构

```
src/
├── main.py              # 入口文件
├── __init__.py
├── agents/              # Agent 实现
│   ├── __init__.py
│   ├── base.py          # Agent 基类
│   ├── product_manager.py
│   ├── architect.py
│   ├── frontend_engineer.py
│   ├── backend_engineer.py
│   └── qa_engineer.py
├── core/                # 核心功能
│   ├── __init__.py
│   ├── manager.py       # 协调器
│   ├── communication.py # 通信中心
│   └── task_manager.py
├── config/              # 配置管理
│   ├── __init__.py
│   └── settings.py
└── storage/             # 存储层
    ├── __init__.py
    └── project_store.py
```

### 命名规范

- **模块/函数/变量**: snake_case (如 `create_project`, `message_history`)
- **类名**: PascalCase (如 `BaseAgent`, `ManagerCoordinator`)
- **常量**: SCREAMING_SNAKE_CASE (如 `MAX_RETRIES`, `DEFAULT_TIMEOUT`)
- **私有成员**: 前缀 `_` (如 `_config`, `_callbacks`)

### 类型注解

- 所有函数必须包含类型注解
- 使用 `typing` 模块的类型 (如 `List`, `Dict`, `Optional`, `Any`)
- 类属性和实例变量需标注类型

```python
from typing import List, Dict, Optional, Any

def process_message(self, message: Message) -> Message:
    ...

messages: List[Message] = []
config: Optional[AppConfig] = None
```

### Docstring 规范

使用中文撰写 docstring，说明函数/类的功能：

```python
def create_project(name: str, description: str) -> Project:
    """创建新项目
    
    Args:
        name: 项目名称
        description: 项目描述
    
    Returns:
        创建的 Project 对象
    """
    ...
```

### Dataclass 使用

优先使用 dataclass 定义数据结构：

```python
from dataclasses import dataclass, field
from typing import Dict, Any
from datetime import datetime
import uuid

@dataclass
class Message:
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    receiver: str = ""
    content: str = ""
    msg_type: str = "task"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
```

### 导入规范

- 标准库导入放最前
- 第三方库导入放中间
- 本地项目导入放最后
- 每组之间用空行分隔
- 使用相对导入

```python
import os
import sys
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from ..agents.base import BaseAgent, Message, Task
from ..config import init_config
```

### 格式化

- 使用 f-string 进行字符串格式化
- 4 空格缩进
- 每行最多 100 字符（参考现有代码）

```python
# Good
result = f"Project {project.name} created successfully"
status = coordinator.get_project_status()

# Avoid
result = "Project " + project.name + " created successfully"
```

### 错误处理

使用 try/except 处理异常，记录错误信息：

```python
try:
    result = process_request(user_input)
except Exception as e:
    print(f"处理请求失败: {e}")
    return None
```

### 枚举类型

使用 `enum` 模块定义枚举：

```python
from enum import Enum

class MessageType(Enum):
    TASK = "task"
    RESULT = "result"
    QUESTION = "question"
    APPROVAL = "approval"
    NOTIFICATION = "notification"
    BROADCAST = "broadcast"
```

### 常量定义

配置类使用 dataclass，常量放模块顶部或配置类中：

```python
# 模块级常量
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3

# 配置类
@dataclass
class LLMConfig:
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 4096
```

### 测试规范

测试文件放在 `tests/` 目录，命名 `test_*.py`：

```python
import pytest
from src.core.manager import ManagerCoordinator, Project

class TestManager:
    def test_create_project(self):
        coordinator = ManagerCoordinator()
        project = coordinator.create_project("测试项目", "描述")
        assert project.name == "测试项目"
        assert project.status == "created"
```

### Git 提交规范

- 使用英文提交信息
- 提交前运行格式化和检查
- 保持提交粒度适中

```bash
# 提交前检查
uv run black src/ && uv run ruff check src/ && uv run pytest
```

## 注意事项

1. **API Key**: 使用 `OPENAI_API_KEY` 环境变量或 `.env` 文件配置
2. **数据目录**: 默认使用 `./data` 目录存储项目数据
3. **调试模式**: 设置 `debug=True` 可启用详细日志
4. **虚拟环境**: 开发时始终激活 `.venv` 环境
