#!/usr/bin/env python3
"""
后端服务直接启动脚本
"""

import sys
import os
from pathlib import Path

# 添加父目录到Python路径，以便导入模块
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(current_dir))

import uvicorn

if __name__ == "__main__":
    # 创建上传目录
    os.makedirs("uploads", exist_ok=True)
    print("📁 创建上传目录")
    
    print("🏥 医疗知识库RAG问答系统 - 后端服务")
    print("=" * 50)
    print("正在启动FastAPI服务器...")
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("按 Ctrl+C 停止服务\n")
    
    try:
        uvicorn.run(
            "app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)
