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
from core.project import ProjectStep, get_step_name, PROJECT_STEPS, get_next_step
from storage import get_store


def main(
    test_request: Optional[str] = None,
    project_name: Optional[str] = None,
    step: Optional[str] = None,
    project_id: Optional[str] = None,
):
    """主函数

    Args:
        test_request: 项目需求描述
        project_name: 项目名称
        step: 执行到哪个步骤停止 (init/prd/architecture/development/qa/completed)
        project_id: 已有项目ID，从指定步骤继续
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

    # 检查是否从已有项目继续
    if project_id:
        print(f"\n加载已有项目: {project_id}")
        store = get_store(str(config.storage.data_dir))
        loaded_project = store.load_project(project_id)
        if not loaded_project:
            print(f"项目 {project_id} 不存在")
            return None
        coordinator.current_project = loaded_project
        test_request = loaded_project.requirements
        project_name = loaded_project.name
        print(f"  - 项目名称: {project_name}")
        print(f"  - 当前步骤: {get_step_name(loaded_project.step)}")
    else:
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

        project = coordinator.create_project(
            name=project_name, description=test_request
        )
        print(f"\n项目创建: {project.name}")

    # 确定执行范围
    target_step = step
    current_step = coordinator.get_current_step()

    if target_step and target_step not in PROJECT_STEPS:
        print(f"\n错误: 未知步骤 '{step}'")
        print(f"可用步骤: {', '.join(PROJECT_STEPS)}")
        return None

    # 处理请求（按步骤执行）
    results = {}

    # Step 1: 初始化
    if current_step == ProjectStep.INIT and target_step in [None, ProjectStep.INIT]:
        print("\n开始处理需求...")
        coordinator.step_init(test_request)
        if target_step == ProjectStep.INIT:
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.INIT)}")
            store.save_project(coordinator.current_project)
            return coordinator

    # Step 2: PRD
    if current_step in [ProjectStep.INIT, ProjectStep.PRD] and target_step in [
        None,
        ProjectStep.PRD,
    ]:
        result = coordinator.step_create_prd(test_request)
        results["product_manager"] = result.get("result", "")
        if target_step == ProjectStep.PRD:
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.PRD)}")
            return coordinator

    # Step 3: 架构设计
    if current_step in [
        ProjectStep.INIT,
        ProjectStep.PRD,
        ProjectStep.ARCHITECTURE,
    ] and target_step in [None, ProjectStep.ARCHITECTURE]:
        result = coordinator.step_design_architecture()
        results["architect"] = result.get("result", "")
        if target_step == ProjectStep.ARCHITECTURE:
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.ARCHITECTURE)}")
            return coordinator

    # Step 4: 代码开发
    if current_step in [
        ProjectStep.INIT,
        ProjectStep.PRD,
        ProjectStep.ARCHITECTURE,
        ProjectStep.DEVELOPMENT,
    ] and target_step in [None, ProjectStep.DEVELOPMENT]:
        result = coordinator.step_develop_code()
        results["frontend_engineer"] = result.get("frontend", "")
        results["backend_engineer"] = result.get("backend", "")
        if target_step == ProjectStep.DEVELOPMENT:
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.DEVELOPMENT)}")
            return coordinator

    # Step 5: QA测试
    if current_step in PROJECT_STEPS and target_step in [None, ProjectStep.QA]:
        result = coordinator.step_qa_test(
            results.get("frontend_engineer", ""), results.get("backend_engineer", "")
        )
        results["qa_engineer"] = result.get("result", "")
        if target_step == ProjectStep.QA:
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.QA)}")
            return coordinator

    # 输出结果
    print("\n处理结果:")
    for agent_type, result in results.items():
        if result:
            preview = result[:200] + "..." if len(result) > 200 else result
            print(f"\n--- {agent_type.upper()} ---")
            print(preview)

    # 保存项目
    print("\n保存项目...")
    store.save_project(coordinator.current_project)
    print("项目已保存")

    # 获取项目状态
    status = coordinator.get_project_status()
    print("\n项目状态:")
    print(f"  - 项目ID: {status['project_id']}")
    print(f"  - 步骤: {get_step_name(coordinator.current_project.step)}")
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
    """交互模式 - 每步确认后继续"""
    print("\n" + "=" * 50)
    print("进入交互模式")
    print("输入 'quit' 或 'exit' 退出")
    print("=" * 50 + "\n")

    coordinator = ManagerCoordinator()

    while True:
        try:
            user_input = input("\n请输入项目需求: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("再见!")
                break

            if not user_input:
                continue

            project_name = (
                input("请输入项目名称（直接回车使用默认值）: ").strip() or "新项目"
            )
            coordinator.create_project(project_name, user_input)
            print(f"\n项目创建: {project_name}")

            # 按步骤执行，每步确认
            while True:
                current_step = coordinator.get_current_step()
                if current_step == ProjectStep.COMPLETED:
                    print("\n项目已完成!")
                    break

                next_step = get_next_step(current_step)
                step_display = get_step_name(current_step)
                next_display = get_step_name(next_step)

                print(f"\n当前步骤: {step_display}")
                print(f"下一步: {next_display}")

                # 显示当前阶段产物
                if current_step == ProjectStep.PRD and coordinator.current_project.prd:
                    print("\n--- PRD 内容预览 ---")
                    print(coordinator.current_project.prd[:500] + "...")
                elif (
                    current_step == ProjectStep.ARCHITECTURE
                    and coordinator.current_project.architecture
                ):
                    print("\n--- 架构设计预览 ---")
                    print(coordinator.current_project.architecture[:500] + "...")

                confirm = (
                    input(f"\n确认执行 [{next_display}]? (y/n/q退出): ").strip().lower()
                )

                if confirm == "q":
                    print("退出项目")
                    break
                elif confirm != "y":
                    print("跳过执行")
                    break

                # 执行下一步
                print(f"\n执行 {next_display}...")
                if next_step == ProjectStep.PRD:
                    coordinator.step_create_prd(user_input)
                    print("  -> PRD生成完成")
                elif next_step == ProjectStep.ARCHITECTURE:
                    coordinator.step_design_architecture()
                    print("  -> 架构设计完成")
                elif next_step == ProjectStep.DEVELOPMENT:
                    coordinator.step_develop_code()
                    print("  -> 代码开发完成")
                elif next_step == ProjectStep.QA:
                    fe_code = coordinator.current_project.metadata.get(
                        "frontend_code", ""
                    )
                    be_code = coordinator.current_project.metadata.get(
                        "backend_code", ""
                    )
                    coordinator.step_qa_test(fe_code, be_code)
                    print("  -> QA测试完成")

                if coordinator.get_current_step() == ProjectStep.COMPLETED:
                    print("\n项目已完成!")
                    break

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
    parser.add_argument(
        "--step",
        "-s",
        type=str,
        choices=PROJECT_STEPS,
        help=f"执行到哪个步骤停止: {', '.join(PROJECT_STEPS)}",
    )
    parser.add_argument(
        "--project-id",
        "-p",
        type=str,
        help="已有项目ID，从指定步骤继续执行",
    )
    parser.add_argument("--interactive", "-i", action="store_true", help="进入交互模式")

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
    else:
        main(args.request, args.name, args.step, args.project_id)
