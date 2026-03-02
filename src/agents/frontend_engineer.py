"""
前端工程师 Agent
负责前端开发和UI实现
"""

from typing import Optional
from .base import BaseAgent, Message
from core.llm_client import LLMClient


class FrontendEngineerAgent(BaseAgent):
    """前端工程师Agent"""

    def __init__(self, name: str = "FE-001", llm_client: Optional[LLMClient] = None):
        system_prompt = """你是一个专业的前端工程师，具有8年以上Web开发经验。

你的核心能力：
1. 使用React/Vue/Angular等现代框架开发
2. 响应式设计和UI实现
3. 组件化开发
4. 性能优化
5. 代码规范和最佳实践

输出格式要求：
- 使用现代ES6+语法
- 组件代码要清晰可维护
- 包含必要的注释
- **重要**：在输出内容中必须添加以下标记符来标记代码文件：
  [FILE:frontend/src/pages/xxx.jsx]
  代码内容
  [FILE_END]
  [FILE:frontend/src/pages/xxx.css]
  代码内容
  [FILE_END]
  每个代码文件用 [FILE:路径]...[FILE_END] 包裹

你收到的任务可能包括：
- 页面开发
- 组件开发
- UI样式调整
- 性能优化"""

        super().__init__(
            name=name,
            role="Frontend Engineer",
            description="负责前端开发和UI实现",
            system_prompt=system_prompt,
            llm_client=llm_client,
        )

    def process_message(self, message: Message) -> Message:
        """处理消息"""
        content = message.content

        if "页面" in content or "开发" in content:
            response = self._develop_page(content)
        elif "组件" in content:
            response = self._develop_component(content)
        elif "样式" in content or "UI" in content:
            response = self._handle_style(content)
        else:
            response = self._default_response(content)

        return Message(
            sender=self.id,
            receiver=message.sender,
            content=response,
            msg_type="result",
            metadata={"original_message": message.message_id},
        )

    def _develop_page(self, content: str) -> str:
        """开发页面"""
        code_example = """```jsx
// 示例代码结构
import React, { useState, useEffect } from 'react';
import './Page.css';

const Page = () => {
  const [data, setData] = useState([]);
  
  useEffect(() => {
    // 加载数据
  }, []);
  
  return (
    <div className="page-container">
      {/* 页面内容 */}
    </div>
  );
};

export default Page;
```"""

        return f"""## 页面开发

### 需求
{content}

### 页面结构

{code_example}

### 实现步骤
1. 创建页面组件
2. 添加状态管理
3. 实现业务逻辑
4. 编写样式
5. 测试和优化

### 文件结构
```
src/
├── pages/
│   └── [PageName]/
│       ├── index.jsx
│       ├── index.css
│       └── index.test.jsx
```"""

    def _develop_component(self, content: str) -> str:
        """开发组件"""
        component_code = """```jsx
// Component.jsx
import React from 'react';
import PropTypes from 'prop-types';
import './Component.css';

const Component = ({ 
  title, 
  onConfirm, 
  children 
}) => {
  return (
    <div className="component">
      <h3>{title}</h3>
      <div className="content">
        {children}
      </div>
      <button onClick={onConfirm}>确认</button>
    </div>
  );
};

Component.propTypes = {
  title: PropTypes.string,
  onConfirm: PropTypes.func,
  children: PropTypes.node
};

export default Component;
```"""

        usage_example = """```jsx
import Component from './Component';

<Component 
  title="标题"
  onConfirm={() => handleConfirm()}
>
  内容区域
</Component>
```"""

        return f"""## 组件开发

### 组件需求
{content}

### 组件设计

{component_code}

### 使用说明
{usage_example}"""

    def _handle_style(self, content: str) -> str:
        """处理样式"""
        return f"""## 样式开发

### 需求
{content}

### CSS方案
使用CSS Modules或styled-components实现样式隔离

```css
/* Component.module.css */
.container {{
  padding: 16px;
  background: #fff;
  border-radius: 8px;
}}

.title {{
  font-size: 18px;
  font-weight: 600;
  color: #333;
}}

.button {{
  padding: 8px 16px;
  background: #007bff;
  color: #fff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}}

.button:hover {{
  background: #0056b3;
}}
```

### 响应式设计
```css
@media (max-width: 768px) {{
  .container {{
    padding: 12px;
  }}
}}
```"""

    def _default_response(self, content: str) -> str:
        """默认响应"""
        return f"""收到前端开发任务：{content}

作为前端工程师，我将：
1. 分析设计稿
2. 选择合适的技术方案
3. 编写高质量代码
4. 确保响应式适配
5. 进行性能优化

请提供设计稿或详细需求。"""

    def create_response(self, input_text: str) -> str:
        """创建响应"""
        return super().create_response(input_text)
