"""
配置管理模块
"""
import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class LLMConfig:
    """LLM配置"""
    model: str = "gpt-4o"
    api_key: str = os.getenv("OPENAI_API_KEY", "")
    temperature: float = 0.7
    max_tokens: int = 4096


@dataclass
class AgentConfig:
    """Agent基础配置"""
    name: str
    role: str
    description: str
    system_prompt: str


@dataclass
class StorageConfig:
    """存储配置"""
    data_dir: Path = Path("./data")
    db_path: Path = Path("./data/projects.db")


@dataclass
class AppConfig:
    """应用配置"""
    llm: LLMConfig
    storage: StorageConfig
    debug: bool = False


# 全局配置实例
_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """获取全局配置"""
    global _config
    if _config is None:
        _config = AppConfig(
            llm=LLMConfig(),
            storage=StorageConfig()
        )
    return _config


def init_config(
    model: str = "gpt-4o",
    api_key: Optional[str] = None,
    data_dir: str = "./data",
    debug: bool = False
) -> AppConfig:
    """初始化配置"""
    global _config
    
    api_key = api_key or os.getenv("OPENAI_API_KEY", "")
    
    _config = AppConfig(
        llm=LLMConfig(
            model=model,
            api_key=api_key
        ),
        storage=StorageConfig(
            data_dir=Path(data_dir),
            db_path=Path(data_dir) / "projects.db"
        ),
        debug=debug
    )
    
    # 确保数据目录存在
    _config.storage.data_dir.mkdir(parents=True, exist_ok=True)
    
    return _config


# Agent角色定义
AGENT_ROLES = {
    "product_manager": {
        "name": "产品经理",
        "role": "Product Manager",
        "description": "负责需求分析和管理",
    },
    "architect": {
        "name": "架构师",
        "role": "Architect",
        "description": "负责系统架构设计和技术选型",
    },
    "frontend_engineer": {
        "name": "前端工程师",
        "role": "Frontend Engineer",
        "description": "负责前端开发",
    },
    "backend_engineer": {
        "name": "后端工程师",
        "role": "Backend Engineer",
        "description": "负责后端开发",
    },
    "qa_engineer": {
        "name": "测试工程师",
        "role": "QA Engineer",
        "description": "负责测试和质量保证",
    }
}
