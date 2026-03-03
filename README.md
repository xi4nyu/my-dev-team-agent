# 开发团队 Agent

## 成员

1. 产品经理
2. 架构师
3. 软件工程师(前端，后端)
4. 测试工程师

## 安装

```bash
uv venv
uv pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple
```

## 使用方法

### 方式1: 命令行参数

```bash
cd src
uv run python main.py -r "开发一个简单的用户管理系统"
```

指定项目名称：
```bash
uv run python main.py -r "开发一个用户管理系统" -n "用户管理系统"
```

### 方式2: 交互模式

```bash
cd src
uv run python main.py -i
```

### 方式3: 提示输入

```bash
cd src
uv run python main.py
```

### 参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| --request | -r | 项目需求描述 | （提示输入） |
| --name | -n | 项目名称 | 新项目 |
| --role | -R | 指定执行哪个角色 (pm/arch/fe/be/qa) | 全部 |
| --project-id | -p | 已有项目ID，从指定步骤继续执行 | - |
| --yolo | -y | 执行完整流程（忽略其他限制） | 否 |
| --list | -L | 列出所有项目 | 否 |
| --interactive | -i | 交互模式 | 否 |

## 产物输出

项目产物保存在 `data/{项目ID}/` 目录：
- `PRD.md` - 产品需求文档
- `架构设计.md` - 架构设计文档
- `code/backend/` - 后端代码
- `code/frontend/` - 前端代码
- `test/` - 测试用例和报告
