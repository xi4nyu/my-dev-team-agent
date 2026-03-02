"""
MyClaw - 开发团队Agent
入口文件
"""

from pathlib import Path
from dotenv import load_dotenv
from typing import Optional
from datetime import datetime

project_root = Path(__file__).parent
load_dotenv(project_root / ".env")

from config import init_config
from core import ManagerCoordinator
from storage import get_store


def main(test_request: Optional[str] = None, project_name: Optional[str] = None):
    """主函数

    Args:
        test_request: 项目需求描述
        project_name: 项目名称
    """
    """主函数"""
    start_time = datetime.now()
    print("=" * 50)
    print("MyClaw - 开发团队 Agent")
    print("=" * 50)
    print(f"开始时间: {start_time.strftime('%H:%M:%S')}")

    config = init_config(data_dir="./data", debug=True)

    print("\n配置加载完成:")
    print(f"  - Provider: {config.llm.provider.value}")
    print(f"  - 模型: {config.llm.model}")
    print(f"  - Anthropic Base URL: {config.llm.anthropic_base_url or '(default)'}")
    print(f"  - 数据目录: {config.storage.data_dir}")

    store = get_store(str(config.storage.data_dir))
    print("\n存储初始化完成")

    coordinator = ManagerCoordinator()
    print("\n团队协调器创建完成")
    print(f"  - Agent数量: {len(coordinator.agents)}")
    print("  - Agent列表:")
    for agent_type, agent in coordinator.agents.items():
        print(f"    * {agent_type}: {agent.name} ({agent.role})")

    print("\n" + "=" * 50)
    print("处理项目需求")
    print("=" * 50)

    if not test_request:
        test_request = input("\n请输入项目需求描述: ").strip()
        if not test_request:
            print("未输入需求，退出")
            return None
        project_name = (
            input("请输入项目名称（直接回车使用默认值）: ").strip() or "新项目"
        )
    else:
        project_name = project_name or "新项目"

    print(f"\n项目名称: {project_name}")
    print(f"需求: {test_request}")

    project = coordinator.create_project(name=project_name, description=test_request)
    print(f"\n项目创建: {project.name}")

    # 处理请求（模拟团队协作）
    print("\n开始处理需求...")
    results = coordinator.process_user_request(test_request)

    # 输出结果
    print("\n处理结果:")
    for agent_type, result in results.items():
        print(f"\n--- {agent_type.upper()} ---")
        # 只输出前200个字符
        preview = result[:200] + "..." if len(result) > 200 else result
        print(preview)

    # 保存项目
    print("\n保存项目...")
    store.save_project(project)
    print("项目已保存")

    # 获取项目状态
    status = coordinator.get_project_status()
    print("\n项目状态:")
    print(f"  - 项目ID: {status['project_id']}")
    print(f"  - 状态: {status['status']}")
    print(f"  - 创建时间: {status['created_at']}")

    print("\n" + "=" * 50)
    end_time = datetime.now()
    total_duration = (end_time - start_time).total_seconds()
    print(f"完成时间: {end_time.strftime('%H:%M:%S')}")
    print(f"总耗时: {total_duration:.2f}秒")
    print("执行完成!")
    print("=" * 50)

    return coordinator


def interactive_mode():
    """交互模式"""
    print("\n" + "=" * 50)
    print("进入交互模式")
    print("输入 'quit' 或 'exit' 退出")
    print("=" * 50 + "\n")

    coordinator = ManagerCoordinator()
    coordinator.create_project("新项目", "")

    while True:
        try:
            user_input = input("\n请输入项目需求: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("再见!")
                break

            if not user_input:
                continue

            print("\n处理中...")
            results = coordinator.process_user_request(user_input)

            print("\n处理结果:")
            for agent_type, result in results.items():
                print(f"\n=== {agent_type.upper()} ===")
                print(result[:500] + "..." if len(result) > 500 else result)

        except KeyboardInterrupt:
            print("\n\n再见!")
            break
        except Exception as e:
            print(f"\n错误: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="MyClaw - 开发团队 Agent")
    parser.add_argument("--request", "-r", type=str, help="项目需求描述")
    parser.add_argument("--name", "-n", type=str, default="新项目", help="项目名称")
    parser.add_argument("--interactive", "-i", action="store_true", help="进入交互模式")

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
    else:
        main(args.request, args.name)
