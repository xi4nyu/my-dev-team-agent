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

ROLE_STEPS = {
    "pm": ProjectStep.PRD,
    "arch": ProjectStep.ARCHITECTURE,
    "fe": ProjectStep.DEVELOPMENT,
    "be": ProjectStep.DEVELOPMENT,
    "qa": ProjectStep.QA,
    "product_manager": ProjectStep.PRD,
    "architect": ProjectStep.ARCHITECTURE,
    "frontend": ProjectStep.DEVELOPMENT,
    "backend": ProjectStep.DEVELOPMENT,
}


def main(
    test_request: Optional[str] = None,
    project_name: Optional[str] = None,
    project_id: Optional[str] = None,
    role: Optional[str] = None,
    yolo: bool = False,
):
    """主函数

    Args:
        test_request: 项目需求描述
        project_name: 项目名称
        project_id: 已有项目ID，从指定步骤继续
        role: 指定执行哪个角色 (pm/arch/fe/be/qa)
        yolo: 执行完整流程，忽略其他限制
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

    # 参数验证
    if yolo:
        print("\n[YOLO模式] 执行完整流程")
        target_step = None
        role = None
    elif role:
        if role not in ROLE_STEPS:
            print(f"\n错误: 未知角色 '{role}'")
            print(f"可用角色: {', '.join(ROLE_STEPS.keys())}")
            return None
        if not test_request:
            print("\n错误: 指定角色时必须提供需求描述 (-r/--request)")
            return None
        target_step = ROLE_STEPS[role]
        print(f"\n[角色模式] 执行 {role} 阶段")
    elif not yolo:
        print("\n错误: 请指定 --yolo 执行完整流程 或 --role 指定执行阶段")
        print("  --yolo, -y: 执行完整流程")
        print(f"  --role, -R: 执行指定角色 ({', '.join(ROLE_STEPS.keys())})")
        return None
    else:
        target_step = None

    current_step = coordinator.get_current_step()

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
        if target_step == ProjectStep.PRD:
            pm = coordinator.agents["product_manager"]
            pm.reset_prd_session()

            print("\n" + "=" * 50)
            print("PRD 生成中...")
            print("=" * 50)

            full_content = []

            def on_chunk(chunk: str):
                full_content.append(chunk)
                print(chunk, end="", flush=True)

            try:
                for chunk in pm.create_prd_stream(test_request, on_chunk=on_chunk):
                    pass
            except Exception as e:
                print(f"\n生成PRD时出错: {e}")
                return None

            print("\n" + "=" * 50)

            full_text = "".join(full_content)
            prd_result = pm._parse_prd_result(full_text)
            prd_content = prd_result["prd"]

            coordinator.current_project.prd = prd_content

            prd_dir = Path(f"./data/{coordinator.current_project.project_id}")
            pm.save_prd_to_file(str(prd_dir / "PRD.md"))
            print(f"  -> PRD已保存到: {prd_dir}/PRD.md")

            coordinator.step_create_prd(test_request)
            print("  -> PRD创建完成")

            results["product_manager"] = prd_content
            print(f"\n[暂停] 已完成步骤: {get_step_name(ProjectStep.PRD)}")
            return coordinator
        else:
            result = coordinator.step_create_prd(test_request)
            results["product_manager"] = result.get("result", "")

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
        should_exit = False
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
                    should_exit = True
                    break
                elif confirm != "y":
                    print("跳过执行")
                    break

                # 执行下一步
                print(f"\n执行 {next_display}...")
                if next_step == ProjectStep.PRD:
                    pm = coordinator.agents["product_manager"]
                    pm.reset_prd_session()

                    print("\n" + "=" * 50)
                    print("PRD 生成中...")
                    print("=" * 50)

                    full_content = []
                    buffer = []

                    def on_chunk(chunk: str):
                        buffer.append(chunk)
                        print(chunk, end="", flush=True)

                    try:
                        for chunk in pm.create_prd_stream(
                            user_input, on_chunk=on_chunk
                        ):
                            full_content.append(chunk)
                    except Exception as e:
                        print(f"\n生成PRD时出错: {e}")
                        break

                    print("\n" + "=" * 50)

                    full_text = "".join(full_content)
                    prd_result = pm._parse_prd_result(full_text)
                    prd_content = prd_result["prd"]

                    while True:
                        confirm = (
                            input("\n确认此PRD? (y确认/n反馈/c取消): ").strip().lower()
                        )

                        if confirm == "c":
                            print("取消PRD创建")
                            break
                        elif confirm == "y":
                            coordinator.current_project.prd = prd_content

                            prd_dir = Path(
                                f"./data/{coordinator.current_project.project_id}"
                            )
                            pm.save_prd_to_file(str(prd_dir / "PRD.md"))
                            print(f"  -> PRD已保存到: {prd_dir}/PRD.md")

                            coordinator.step_create_prd(user_input)
                            print("  -> PRD创建完成")
                            break
                        else:
                            print("\n请输入您对PRD的修改意见...")
                            print("(例如：需要添加用户评论功能、修改用户登录流程等)")
                            print("输入完成后按回车继续")

                            feedback = input("\n您的反馈: ").strip()

                            if not feedback:
                                print("未输入反馈，请重新选择")
                                continue

                            print("\n模型处理反馈中...")
                            print("\n" + "=" * 50)
                            print("模型反馈")
                            print("=" * 50)

                            full_content = []

                            def on_chunk_feedback(chunk: str):
                                full_content.append(chunk)
                                print(chunk, end="", flush=True)

                            try:
                                for chunk in pm.create_prd_stream(
                                    user_input, feedback, on_chunk=on_chunk_feedback
                                ):
                                    pass
                            except Exception as e:
                                print(f"\n生成PRD时出错: {e}")
                                break

                            print("\n" + "=" * 50)

                            full_text = "".join(full_content)
                            prd_result = pm._parse_prd_result(full_text)
                            prd_content = prd_result["prd"]

                            print("\n请确认是否接受，或继续反馈修改")
                            print("根据您的反馈，PRD已做以下修改：")
                            print("-" * 40)
                            print(prd_content[:1500])
                            if len(prd_content) > 1500:
                                print("\n... (省略)")
                            print("=" * 50)
                            print("\n请确认是否接受，或继续反馈修改")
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

            if should_exit:
                break

        except KeyboardInterrupt:
            print("\n\n再见!")
            break
        except Exception as e:
            print(f"\n错误: {e}")


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="MyClaw - 开发团队 Agent")
    parser.add_argument("--request", "-r", type=str, help="项目需求描述")
    parser.add_argument("--name", "-n", type=str, default="新项目", help="项目名称")
    parser.add_argument(
        "--role",
        "-R",
        type=str,
        choices=list(ROLE_STEPS.keys()),
        help=f"指定执行哪个角色 (pm/arch/fe/be/qa): {', '.join(ROLE_STEPS.keys())}",
    )
    parser.add_argument(
        "--project-id",
        "-p",
        type=str,
        help="已有项目ID，从指定步骤继续执行",
    )
    parser.add_argument(
        "--yolo",
        "-y",
        action="store_true",
        help="执行完整流程（忽略其他限制）",
    )
    parser.add_argument("--interactive", "-i", action="store_true", help="进入交互模式")
    parser.add_argument("--list", "-L", action="store_true", help="列出所有项目")
    parser.add_argument(
        "--skills", "-s", action="store_true", help="列出所有可用的skills"
    )

    args = parser.parse_args()

    if args.skills:
        from agents.skill_loader import SkillLoader

        loader = SkillLoader()
        skills = loader.get_all_skills()
        if not skills:
            print("暂无skills，请将skill目录添加到 src/.agents/skills/")
        else:
            print(f"\n可用 skills ({len(skills)} 个):\n")
            for name, content in skills.items():
                keywords = loader.KEYWORDS.get(name, [])
                print(f"  - {name}")
                if keywords:
                    print(f"    关键词: {', '.join(keywords)}")
                print()
        sys.exit(0)

    if args.list:
        store = get_store()
        projects = store.list_projects()
        stats = store.get_statistics()
        if not projects:
            print("暂无项目")
        else:
            print(f"\n共有 {stats['total_projects']} 个项目:\n")
            print(f"{'项目ID':<40} {'名称':<20} {'状态':<12} {'更新时间'}")
            print("-" * 90)
            for p in projects:
                print(
                    f"{p['project_id']:<40} {p['name']:<20} {p['status']:<12} {p['updated_at']}"
                )
        sys.exit(0)
    elif args.interactive:
        interactive_mode()
    else:
        main(args.request, args.name, args.project_id, args.role, args.yolo)
