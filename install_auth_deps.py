#!/usr/bin/env python3
"""
医疗知识库RAG问答系统 - 用户认证依赖安装脚本
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """执行命令并显示进度"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description}完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description}失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

def main():
    print("🏥 医疗知识库RAG问答系统 - 用户认证功能依赖安装")
    print("=" * 60)
    
    # 检查是否在项目根目录
    if not Path("requirements.txt").exists():
        print("❌ 请在项目根目录运行此脚本")
        sys.exit(1)
    
    print("📦 安装后端Python依赖...")
    
    # 安装Python依赖
    backend_deps = [
        "python-jose[cryptography]==3.3.0",
        "passlib[bcrypt]==1.7.4",
        "sqlalchemy==2.0.23",
        "databases[sqlite]==0.8.0",
        "alembic==1.13.1"
    ]
    
    for dep in backend_deps:
        if not run_command(f"pip install {dep}", f"安装 {dep}"):
            print(f"❌ 安装 {dep} 失败，请手动安装")
    
    print("\n📦 安装前端依赖...")
    
    # 检查是否存在前端目录
    if Path("frontend").exists():
        os.chdir("frontend")
        
        # 安装pinia
        if not run_command("npm install pinia@^2.1.6", "安装 Pinia 状态管理"):
            print("❌ 安装前端依赖失败，请手动运行: cd frontend && npm install pinia")
        
        os.chdir("..")
    else:
        print("⚠️ 前端目录不存在，跳过前端依赖安装")
    
    print("\n🎉 依赖安装完成！")
    print("\n📋 接下来的步骤:")
    print("1. 运行 python run_backend.py 启动后端服务")
    print("2. 在新终端运行 cd frontend && npm run dev 启动前端")
    print("3. 访问 http://localhost:3000 使用系统")
    print("4. 默认管理员账户: admin / admin123")
    
    print("\n🔐 新增功能:")
    print("- 用户注册和登录系统")
    print("- JWT token认证")
    print("- 角色权限管理")
    print("- 管理员后台界面")
    print("- 用户会话记录")
    print("- 系统操作日志")

if __name__ == "__main__":
    main()
