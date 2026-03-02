"""
项目数据存储模块
使用JSON文件进行持久化存储
"""
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import asdict, dataclass
import uuid
from datetime import datetime

from ..core.manager import Project


class ProjectStore:
    """项目存储类"""
    
    def __init__(self, data_dir: str = "./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.projects_file = self.data_dir / "projects.json"
        self._ensure_storage_file()
    
    def _ensure_storage_file(self) -> None:
        """确保存储文件存在"""
        if not self.projects_file.exists():
            self._save_data({})
    
    def _load_data(self) -> Dict[str, Any]:
        """加载数据"""
        try:
            with open(self.projects_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_data(self, data: Dict[str, Any]) -> None:
        """保存数据"""
        with open(self.projects_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def save_project(self, project: Project) -> bool:
        """保存项目"""
        try:
            data = self._load_data()
            data[project.project_id] = {
                "project_id": project.project_id,
                "name": project.name,
                "description": project.description,
                "status": project.status,
                "created_at": project.created_at,
                "updated_at": project.updated_at,
                "requirements": project.requirements,
                "prd": project.prd,
                "architecture": project.architecture,
                "tasks": [asdict(task) for task in project.tasks],
                "metadata": project.metadata
            }
            self._save_data(data)
            return True
        except Exception as e:
            print(f"Save project error: {e}")
            return False
    
    def load_project(self, project_id: str) -> Optional[Project]:
        """加载项目"""
        data = self._load_data()
        project_data = data.get(project_id)
        
        if not project_data:
            return None
        
        # 重新构建Project对象
        # 注意：Task对象需要单独处理
        project = Project(
            project_id=project_data.get("project_id", ""),
            name=project_data.get("name", ""),
            description=project_data.get("description", ""),
            status=project_data.get("status", "created"),
            created_at=project_data.get("created_at", ""),
            updated_at=project_data.get("updated_at", ""),
            requirements=project_data.get("requirements", ""),
            prd=project_data.get("prd", ""),
            architecture=project_data.get("architecture", ""),
            metadata=project_data.get("metadata", {})
        )
        
        # 恢复任务（简化处理，实际需要Task类）
        # tasks_data = project_data.get("tasks", [])
        
        return project
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """列出所有项目"""
        data = self._load_data()
        projects = []
        
        for project_id, project_data in data.items():
            projects.append({
                "project_id": project_id,
                "name": project_data.get("name"),
                "description": project_data.get("description"),
                "status": project_data.get("status"),
                "created_at": project_data.get("created_at"),
                "updated_at": project_data.get("updated_at")
            })
        
        # 按更新时间排序
        projects.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return projects
    
    def delete_project(self, project_id: str) -> bool:
        """删除项目"""
        try:
            data = self._load_data()
            if project_id in data:
                del data[project_id]
                self._save_data(data)
                return True
            return False
        except Exception as e:
            print(f"Delete project error: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        data = self._load_data()
        
        status_counts = {}
        for project_data in data.values():
            status = project_data.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "total_projects": len(data),
            "by_status": status_counts
        }


# 全局存储实例
_store: Optional[ProjectStore] = None


def get_store(data_dir: str = "./data") -> ProjectStore:
    """获取全局存储实例"""
    global _store
    if _store is None:
        _store = ProjectStore(data_dir)
    return _store
