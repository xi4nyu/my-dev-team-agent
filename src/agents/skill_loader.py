from pathlib import Path
from typing import Optional


class SkillLoader:
    """Skill 加载器"""

    KEYWORDS = {
        "frontend-design": ["前端", "界面", "UI", "design", "页面", "前端设计"],
        "browser-use": ["浏览器", "browser", "自动化", "测试", "网页"],
        "skill-creator": ["创建skill", "新skill", "自定义skill"],
    }

    def __init__(self, skills_dir: Path = None):
        self.skills_dir = skills_dir or (
            Path(__file__).parent.parent / ".agents" / "skills"
        )
        self.skills: dict[str, str] = {}
        self._load_all()

    def _load_all(self):
        if not self.skills_dir.exists():
            return
        for item in self.skills_dir.iterdir():
            if item.is_dir() and (item / "SKILL.md").exists():
                self.skills[item.name] = (item / "SKILL.md").read_text(encoding="utf-8")

    def get_skill(self, name: str) -> str:
        """获取指定 skill 内容"""
        return self.skills.get(name, "")

    def get_all_skills(self) -> dict[str, str]:
        """获取所有已加载的 skills"""
        return self.skills.copy()

    def find_matching_skill(self, query: str) -> Optional[str]:
        """根据关键词匹配 skill，返回匹配的 skill 内容"""
        query_lower = query.lower()
        for skill_name, keywords in self.KEYWORDS.items():
            if any(kw in query_lower for kw in keywords):
                return self.get_skill(skill_name)
        return None

    def get_matched_skill_name(self, query: str) -> Optional[str]:
        """根据关键词匹配 skill，返回 skill 名称"""
        query_lower = query.lower()
        for skill_name, keywords in self.KEYWORDS.items():
            if any(kw in query_lower for kw in keywords):
                return skill_name
        return None
