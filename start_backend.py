#!/usr/bin/env python3
"""
医疗知识库RAG问答系统后端启动脚本
"""

import os
import sys
import subprocess
import uvicorn
from pathlib import Path

def check_requirements():
    """检查是否安装了必要的依赖"""
    try:
        import fastapi
        import langchain
        import chromadb
        import sentence_transformers
        print("✓ 所有依赖已安装")
        return True
    except ImportError as e:
        print(f"✗ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def create_directories():
    """创建必要的目录"""
    dirs = ["uploads", "chroma_db"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"✓ 创建目录: {dir_name}")

def main():
    print("🏥 医疗知识库RAG问答系统 - 后端启动")
    print("=" * 50)
    
    # 检查依赖
    if not check_requirements():
        sys.exit(1)
    
    # 创建目录
    create_directories()
    
    # 检查backend目录
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("✗ backend目录不存在")
        sys.exit(1)
    
    print("\n🚀 启动FastAPI服务器...")
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("按 Ctrl+C 停止服务\n")
    
    try:
        # 使用backend目录下的run.py启动服务器
        subprocess.run([sys.executable, "backend/run.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"✗ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 