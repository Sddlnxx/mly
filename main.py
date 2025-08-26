#!/usr/bin/env python3
"""
医疗知识库RAG问答系统 - 主启动脚本

这个脚本提供了系统的主要启动选项：
1. 启动后端服务
2. 检查系统状态
3. 安装依赖
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """打印系统横幅"""
    print("\n" + "="*60)
    print("    🏥 医疗知识库RAG问答系统")
    print("    Medical RAG Q&A System")
    print("="*60)
    print("    基于RAG技术的智能医疗问答平台")
    print("    技术栈: FastAPI + Vue 3 + LangChain + ChromaDB")
    print("="*60 + "\n")

def check_environment():
    """检查运行环境"""
    print("🔍 检查运行环境...")
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ Python版本需要3.8或更高")
        return False
    else:
        print(f"✅ Python版本: {sys.version.split()[0]}")
    
    # 检查必要文件
    required_files = [
        "requirements.txt",
        "backend/app.py",
        "backend/rag_system.py",
        "frontend/package.json"
    ]
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ 找到文件: {file_path}")
        else:
            print(f"❌ 缺少文件: {file_path}")
            return False
    
    return True

def install_dependencies():
    """安装依赖"""
    print("\n📦 安装Python依赖...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("✅ Python依赖安装完成")
    except subprocess.CalledProcessError:
        print("❌ Python依赖安装失败")
        return False
    
    print("\n📦 安装前端依赖...")
    try:
        os.chdir("frontend")
        subprocess.run(["npm", "install"], check=True)
        os.chdir("..")
        print("✅ 前端依赖安装完成")
        return True
    except subprocess.CalledProcessError:
        print("❌ 前端依赖安装失败，请确保已安装Node.js")
        os.chdir("..")
        return False

def start_backend():
    """启动后端服务"""
    print("\n🚀 启动后端服务...")
    try:
        # 使用简化版启动脚本
        subprocess.run([sys.executable, "run_backend.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 后端服务已停止")
    except Exception as e:
        print(f"❌ 启动后端服务失败: {e}")
        print("提示: 请确保已安装所有依赖")

def show_menu():
    """显示主菜单"""
    print("请选择操作:")
    print("1. 🚀 启动后端服务")
    print("2. 📦 安装依赖")
    print("3. 🔍 检查系统状态") 
    print("4. 📖 查看使用说明")
    print("5. 🏁 启动完整系统 (Windows)")
    print("0. 🚪 退出")
    print("-" * 30)

def show_usage():
    """显示使用说明"""
    print("\n📖 使用说明:")
    print("1. 首次使用请先选择'安装依赖'")
    print("2. 启动后端服务后，在frontend目录运行 'npm run dev' 启动前端")
    print("3. 访问 http://localhost:3000 使用系统")
    print("4. API文档: http://localhost:8000/docs")
    print("\n💡 提示:")
    print("- 支持PDF、TXT、DOCX格式的医疗文档")
    print("- 系统已预装常见疾病诊断、急救知识等医疗文档")
    print("- 回答结果仅供参考，请及时咨询专业医生")

def start_full_system():
    """启动完整系统 (Windows)"""
    if os.name == 'nt':  # Windows
        print("\n🏁 启动完整系统...")
        os.system("start_system.bat")
    else:
        print("\n❌ 此功能仅支持Windows系统")
        print("请手动启动:")
        print("1. 终端1: python start_backend.py")
        print("2. 终端2: cd frontend && npm run dev")

def main():
    """主函数"""
    print_banner()
    
    while True:
        show_menu()
        choice = input("请输入选项 (0-5): ").strip()
        
        if choice == "1":
            if check_environment():
                start_backend()
            else:
                print("❌ 环境检查失败，请先安装依赖")
        elif choice == "2":
            install_dependencies()
        elif choice == "3":
            check_environment()
        elif choice == "4":
            show_usage()
        elif choice == "5":
            start_full_system()
        elif choice == "0":
            print("\n👋 感谢使用医疗知识库RAG问答系统!")
            break
        else:
            print("❌ 无效选项，请重新选择")
        
        if choice != "0":
            input("\n按回车键继续...")
            print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断，系统退出")
    except Exception as e:
        print(f"\n❌ 系统错误: {e}")
        sys.exit(1)
