#!/usr/bin/env python3
"""
文档重新同步脚本
将数据库中的文档重新处理并添加到ChromaDB
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, Document as DocumentModel, create_tables
from rag_system import MedicalRAGSystem

async def resync_documents():
    """重新同步文档到ChromaDB"""
    print("开始重新同步文档到ChromaDB...")
    
    # 确保数据库表存在
    create_tables()
    
    # 初始化RAG系统
    rag_system = MedicalRAGSystem()
    await rag_system.initialize()
    
    db = SessionLocal()
    try:
        # 获取所有活跃的上传文档
        documents = db.query(DocumentModel).filter(
            DocumentModel.status == "active",
            DocumentModel.is_preset == False
        ).all()
        
        synced_count = 0
        failed_count = 0
        
        for doc in documents:
            try:
                # 检查文件是否存在
                if not os.path.exists(doc.file_path):
                    print(f"文件不存在，跳过: {doc.filename}")
                    continue
                
                print(f"重新处理文档: {doc.filename}")
                
                # 重新处理文档
                result = await rag_system.add_document(doc.file_path, doc.uploaded_by)
                
                # 更新chunks数量
                doc.chunks_count = result['chunks_count']
                db.commit()
                
                synced_count += 1
                print(f"✓ 同步完成: {doc.filename} ({result['chunks_count']} 个片段)")
                
            except Exception as e:
                failed_count += 1
                print(f"✗ 同步失败: {doc.filename} - {str(e)}")
        
        print(f"\n同步完成！")
        print(f"成功: {synced_count} 个文档")
        print(f"失败: {failed_count} 个文档")
        
    except Exception as e:
        print(f"同步失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(resync_documents())
