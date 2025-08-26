@echo off
title 医疗知识库RAG问答系统

echo.
echo    🏥 医疗知识库RAG问答系统
echo    ========================
echo.
echo    正在启动系统...
echo.

REM 启动后端服务
echo [1/2] 启动后端服务...
start "后端服务" cmd /c "python start_backend.py"

REM 等待后端启动
timeout /t 5 /nobreak >nul

REM 启动前端服务
echo [2/2] 启动前端服务...
start "前端服务" cmd /c "start_frontend.bat"

echo.
echo ✅ 系统启动完成!
echo.
echo 📱 前端界面: http://localhost:3000
echo 🔧 后端API:  http://localhost:8000
echo 📚 API文档:  http://localhost:8000/docs
echo.
echo 💡 提示: 关闭此窗口将停止整个系统
echo.

pause 