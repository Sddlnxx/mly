#!/usr/bin/env python3
"""
创建上传目录的脚本
"""
import os

def create_uploads_directory():
    """创建上传目录"""
    uploads_dir = "uploads"
    
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
        print(f"✅ 创建上传目录: {uploads_dir}")
    else:
        print(f"📁 上传目录已存在: {uploads_dir}")

if __name__ == "__main__":
    create_uploads_directory()
