from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os
import shutil
from typing import List, Optional
import logging

from rag_system import MedicalRAGSystem
from database import get_db, create_tables, User, UserSession, SystemLog
from auth import (
    authenticate_user, create_user, create_access_token, get_current_user,
    get_current_active_user, get_current_admin_user, create_default_admin,
    UserCreate, UserResponse, UserLogin, Token, ACCESS_TOKEN_EXPIRE_MINUTES
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="医疗知识库RAG问答系统", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化RAG系统
rag_system = MedicalRAGSystem()

# 数据模型
class QuestionRequest(BaseModel):
    question: str
    session_id: str  # 新增session_id
    use_uploaded_docs: bool = True

class UploadRequest(BaseModel):
    session_id: str  # 新增上传请求模型

class DocumentInfo(BaseModel):
    filename: str
    size: int
    upload_time: str

class AnswerResponse(BaseModel):
    question: str
    answer: str
    source: str  # 'rag' 或 'llm'
    sources: List[str] = []
    confidence: float = 0.0
    message: str = ""  # 用于显示"未检索到相关内容，以下为AI智能解答"

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化系统"""
    logger.info("正在初始化数据库...")
    create_tables()
    
    # 创建默认管理员账户
    db = next(get_db())
    create_default_admin(db)
    db.close()
    
    logger.info("正在初始化医疗知识库RAG系统...")
    await rag_system.initialize()
    logger.info("系统初始化完成")

@app.get("/")
async def root():
    return {"message": "医疗知识库RAG问答系统API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "system": "ready"}

# ========== 用户认证相关路由 ==========

@app.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    try:
        db_user = create_user(db, user)
        logger.info(f"新用户注册: {user.username}")
        # 转换为响应模型
        return UserResponse(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            full_name=db_user.full_name,
            is_active=db_user.is_active,
            is_admin=db_user.is_admin,
            created_at=db_user.created_at,
            last_login=db_user.last_login
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"用户注册失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """用户登录"""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    db.commit()
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    logger.info(f"用户登录: {user.username}")
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """获取当前用户信息"""
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        is_admin=current_user.is_admin,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )

@app.get("/users", response_model=List[UserResponse])
async def get_users(
    skip: int = 0, 
    limit: int = 100, 
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取用户列表（管理员权限）"""
    users = db.query(User).offset(skip).limit(limit).all()
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_admin=user.is_admin,
            created_at=user.created_at,
            last_login=user.last_login
        ) for user in users
    ]

@app.put("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """切换用户激活状态（管理员权限）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.is_active = not user.is_active
    db.commit()
    
    action = "激活" if user.is_active else "禁用"
    logger.info(f"管理员 {current_user.username} {action}了用户 {user.username}")
    
    return {"message": f"用户 {user.username} 已{action}"}

@app.put("/users/{user_id}/toggle-admin")
async def toggle_user_admin(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """切换用户管理员权限（管理员权限）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能修改自己的管理员权限")
    
    user.is_admin = not user.is_admin
    db.commit()
    
    action = "授予" if user.is_admin else "撤销"
    logger.info(f"管理员 {current_user.username} {action}了用户 {user.username} 的管理员权限")
    
    return {"message": f"用户 {user.username} 的管理员权限已{action}"}

# ========== 文档管理相关路由（需要用户认证）==========

@app.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...), 
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """上传医疗文档（管理员权限）"""
    try:
        # 验证文件类型
        if not file.filename.endswith(('.pdf', '.txt', '.docx')):
            raise HTTPException(status_code=400, detail="只支持PDF、TXT和DOCX文件")
        
        # 保存文件
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 处理文档并添加到向量数据库
        result = await rag_system.add_document(file_path, current_user.id)
        
        # 记录日志
        log = SystemLog(
            user_id=current_user.id,
            action="上传文档",
            details=f"文件名: {file.filename}, 处理片段: {result['chunks_count']}",
            ip_address="127.0.0.1"  # TODO: 获取真实IP
        )
        db.add(log)
        db.commit()
        
        logger.info(f"用户 {current_user.username} 上传文档: {file.filename}")
        
        return {
            "message": "文档上传成功",
            "filename": file.filename,
            "processed_chunks": result["chunks_count"]
        }
    
    except Exception as e:
        logger.error(f"上传文档失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

@app.post("/upload")
async def upload_session_document(
    file: UploadFile = File(...),
    session_id: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """上传会话文档（普通用户）"""
    try:
        if not session_id:
            raise HTTPException(status_code=400, detail="session_id 是必需的")
            
        # 验证文件类型
        if not file.filename.endswith(('.pdf', '.txt', '.docx')):
            raise HTTPException(status_code=400, detail="只支持PDF、TXT和DOCX文件")
        
        # 按session_id创建目录
        session_upload_dir = f"uploads/session_{session_id}"
        os.makedirs(session_upload_dir, exist_ok=True)
        file_path = os.path.join(session_upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 处理文档并添加到向量数据库（带session_id标记）
        result = await rag_system.add_session_document(file_path, current_user.id, session_id)
        
        # 记录日志
        log = SystemLog(
            user_id=current_user.id,
            action="上传会话文档",
            details=f"会话ID: {session_id}, 文件名: {file.filename}, 处理片段: {result['chunks_count']}",
            ip_address="127.0.0.1"  # TODO: 获取真实IP
        )
        db.add(log)
        db.commit()
        
        logger.info(f"用户 {current_user.username} 上传会话文档: {file.filename}, 会话ID: {session_id}")
        
        return {
            "message": "文档上传成功",
            "filename": file.filename,
            "session_id": session_id,
            "processed_chunks": result["chunks_count"]
        }
    
    except Exception as e:
        logger.error(f"上传会话文档失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

@app.get("/documents")
async def get_documents(current_user: User = Depends(get_current_admin_user)):
    """获取已上传的文档列表（管理员权限）"""
    try:
        documents = rag_system.get_document_list()
        return {"documents": documents}
    except Exception as e:
        logger.error(f"获取文档列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取文档列表失败: {str(e)}")

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(
    request: QuestionRequest, 
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """提问并获取回答（需要登录）"""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="问题不能为空")
        
        if not request.session_id:
            raise HTTPException(status_code=400, detail="session_id 是必需的")
        
        logger.info(f"收到问题: {request.question}, 会话ID: {request.session_id}")
        
        # 使用RAG系统生成回答（带session_id）
        result = await rag_system.answer_session_question(
            question=request.question,
            session_id=request.session_id,
            use_uploaded_docs=request.use_uploaded_docs
        )
        
        # 准备返回数据
        response_data = {
            "question": request.question,
            "answer": result["answer"],
            "source": result["source"],  # 'rag' 或 'llm'
            "sources": result.get("sources", []),
            "confidence": result.get("confidence", 0.0),
            "message": result.get("message", "")
        }
        
        # 保存用户会话记录（不保存历史会话，仅用于日志）
        session = UserSession(
            user_id=current_user.id,
            question=request.question,
            answer=result["answer"],
            confidence=str(result.get("confidence", 0.0))
        )
        db.add(session)
        db.commit()
        
        logger.info(f"用户 {current_user.username} 提问: {request.question[:50]}..., 回答来源: {result['source']}")
        
        return AnswerResponse(**response_data)
    
    except Exception as e:
        logger.error(f"回答问题失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"回答问题失败: {str(e)}")

@app.delete("/session/{session_id}/documents")
async def clear_session_documents(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """清理指定会话的文档"""
    try:
        logger.info(f"用户 {current_user.username} 请求清理会话 {session_id} 的文档")
        
        # 清理会话文档
        result = await rag_system.clear_session_documents(session_id)
        
        # 记录日志
        log = SystemLog(
            user_id=current_user.id,
            action="清理会话文档",
            details=f"会话ID: {session_id}, 清理数量: {result['cleared_count']}",
            ip_address="127.0.0.1"  # TODO: 获取真实IP
        )
        db.add(log)
        db.commit()
        
        return {
            "message": result["message"],
            "session_id": session_id,
            "cleared_count": result["cleared_count"]
        }
    
    except Exception as e:
        logger.error(f"清理会话文档失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"清理失败: {str(e)}")

@app.delete("/documents/{filename}")
async def delete_document(
    filename: str, 
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除文档（管理员权限）"""
    try:
        # URL解码文件名
        from urllib.parse import unquote
        decoded_filename = unquote(filename)
        result = await rag_system.delete_document(decoded_filename)
        
        # 记录日志
        log = SystemLog(
            user_id=current_user.id,
            action="删除文档",
            details=f"文件名: {decoded_filename}",
            ip_address="127.0.0.1"
        )
        db.add(log)
        db.commit()
        
        logger.info(f"管理员 {current_user.username} 删除文档: {filename}")
        return {"message": f"文档 {filename} 删除成功"}
    except Exception as e:
        logger.error(f"删除文档失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除文档失败: {str(e)}")

@app.get("/system/stats")
async def get_system_stats(current_user: User = Depends(get_current_admin_user)):
    """获取系统统计信息（管理员权限）"""
    try:
        stats = await rag_system.get_stats()
        return stats
    except Exception as e:
        logger.error(f"获取系统统计失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取系统统计失败: {str(e)}")

# ========== 管理员专用路由 ==========

@app.get("/admin/dashboard")
async def get_admin_dashboard(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """管理员仪表板数据"""
    try:
        # 用户统计
        total_users = db.query(User).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        admin_users = db.query(User).filter(User.is_admin == True).count()
        
        # 会话统计
        total_sessions = db.query(UserSession).count()
        today_sessions = db.query(UserSession).filter(
            UserSession.created_at >= datetime.utcnow().date()
        ).count()
        
        # 系统日志统计
        total_logs = db.query(SystemLog).count()
        
        # 获取RAG系统统计
        rag_stats = await rag_system.get_stats()
        
        return {
            "users": {
                "total": total_users,
                "active": active_users,
                "admins": admin_users,
                "inactive": total_users - active_users
            },
            "sessions": {
                "total": total_sessions,
                "today": today_sessions
            },
            "system": {
                "total_logs": total_logs,
                "documents": rag_stats.get("documents_count", 0),
                "chunks": rag_stats.get("chunks_count", 0)
            },
            "recent_activity": get_recent_activity(db, limit=10)
        }
    except Exception as e:
        logger.error(f"获取管理员仪表板数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取数据失败: {str(e)}")

@app.get("/admin/logs")
async def get_system_logs(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取系统日志（管理员权限）"""
    logs = db.query(SystemLog).order_by(SystemLog.created_at.desc()).offset(skip).limit(limit).all()
    return {"logs": logs}

@app.get("/admin/sessions")
async def get_user_sessions(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取用户会话记录（管理员权限）"""
    query = db.query(UserSession)
    if user_id:
        query = query.filter(UserSession.user_id == user_id)
    
    sessions = query.order_by(UserSession.created_at.desc()).offset(skip).limit(limit).all()
    return {"sessions": sessions}

def get_recent_activity(db: Session, limit: int = 10):
    """获取最近活动"""
    logs = db.query(SystemLog).order_by(SystemLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "action": log.action,
            "details": log.details,
            "created_at": log.created_at,
            "user_id": log.user_id
        }
        for log in logs
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 