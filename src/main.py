"""
MyClaw - 开发团队Agent
入口文件
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import init_config
from src.core import ManagerCoordinator
from src.storage import get_store


def main():
    """主函数"""
    print("=" * 50)
    print("MyClaw - 开发团队 Agent")
    print("=" * 50)
    
    # 初始化配置
    api_key = os.getenv("OPENAI_API_KEY", "")
    config = init_config(
        model="gpt-4o",
        api_key=api_key,
        data_dir="./data",
        debug=True
    )
    
    print("\n配置加载完成:")
    print(f"  - 模型: {config.llm.model}")
    print(f"  - 数据目录: {config.storage.data_dir}")
    
    # 初始化存储
    store = get_store(str(config.storage.data_dir))
    print("\n存储初始化完成")
    
    # 创建协调器
    coordinator = ManagerCoordinator()
    print("\n团队协调器创建完成")
    print(f"  - Agent数量: {len(coordinator.agents)}")
    print("  - Agent列表:")
    for agent_type, agent in coordinator.agents.items():
        print(f"    * {agent_type}: {agent.name} ({agent.role})")
    
    # 示例：处理用户请求
    print("\n" + "=" * 50)
    print("示例：处理项目需求")
    print("=" * 50)
    
    # 测试请求
    test_request = "开发一个简单的用户管理系统，包含用户注册、登录、个人信息管理功能"
    
    # 创建项目
    project = coordinator.create_project(
        name="用户管理系统",
        description=test_request
    )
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
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="进入交互模式"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    else:
        main()
