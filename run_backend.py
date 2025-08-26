#!/usr/bin/env python3
"""
医疗知识库RAG问答系统 - 简化版后端启动脚本
"""

import os
import sys
from pathlib import Path

# 添加backend目录到Python路径
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def main():
    print("🏥 医疗知识库RAG问答系统 - 后端启动")
    print("=" * 50)
    
    # 创建必要目录
    upload_dir = Path("uploads")
    chroma_dir = Path("chroma_db")
    upload_dir.mkdir(exist_ok=True)
    chroma_dir.mkdir(exist_ok=True)
    print(f"✓ 创建目录: {upload_dir}")
    print(f"✓ 创建目录: {chroma_dir}")
    
    print("\n🚀 启动FastAPI服务器...")
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("按 Ctrl+C 停止服务\n")
    
    try:
        import uvicorn
        
        # 切换到backend目录
        os.chdir("backend")
        
        # 启动服务器
        uvicorn.run(
            "app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except ImportError:
        print("❌ 缺少uvicorn依赖，请先运行: pip install -r requirements.txt")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        print("请检查依赖是否已正确安装")
        sys.exit(1)

if __name__ == "__main__":
    main()
