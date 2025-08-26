@echo off
echo 🏥 医疗知识库RAG问答系统 - 前端启动
echo ================================================

cd frontend

echo 检查依赖...
if not exist "node_modules" (
    echo 正在安装依赖...
    npm install
)

echo.
echo 🚀 启动前端开发服务器...
echo 服务地址: http://localhost:3000
echo 按 Ctrl+C 停止服务
echo.

npm run dev

pause 