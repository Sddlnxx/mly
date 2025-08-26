#!/usr/bin/env python3
"""
文档数据库迁移脚本
将现有上传的文档信息迁移到数据库中
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, Document as DocumentModel, create_tables

def migrate_existing_documents():
    """迁移现有的上传文档到数据库"""
    print("开始迁移现有文档到数据库...")
    
    # 确保数据库表存在
    create_tables()
    
    db = SessionLocal()
    try:
        uploads_dir = Path("uploads")
        if not uploads_dir.exists():
            print("uploads目录不存在，跳过迁移")
            return
        
        migrated_count = 0
        
        for file_path in uploads_dir.glob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.pdf', '.txt', '.docx']:
                filename = file_path.name
                
                # 检查是否已存在
                existing_doc = db.query(DocumentModel).filter(
                    DocumentModel.filename == filename
                ).first()
                
                if not existing_doc:
                    # 创建文档记录
                    doc_record = DocumentModel(
                        filename=filename,
                        original_name=filename,
                        file_path=str(file_path),
                        file_size=file_path.stat().st_size,
                        file_type=file_path.suffix.lower(),
                        upload_time=datetime.fromtimestamp(file_path.stat().st_mtime),
                        chunks_count=0,  # 需要重新处理才能知道确切数量
                        is_preset=False,
                        status="active",
                        uploaded_by=None  # 无法确定上传者
                    )
                    db.add(doc_record)
                    migrated_count += 1
                    print(f"迁移文档: {filename}")
        
        db.commit()
        print(f"迁移完成，共迁移 {migrated_count} 个文档")
        
    except Exception as e:
        print(f"迁移失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    migrate_existing_documents()
