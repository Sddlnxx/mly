# 医疗知识库RAG问答系统 - 部署说明

## 🚀 快速启动

### 方式一：一键启动 (Windows推荐)

1. **双击运行主程序**
   ```bash
   python main.py
   ```
   选择相应的菜单选项来安装依赖和启动系统。

2. **或者使用批处理脚本**
   ```bash
   双击 start_system.bat
   ```

### 方式二：手动启动

1. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **启动后端服务**
   ```bash
   python start_backend.py
   ```

3. **新终端启动前端服务**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **访问系统**
   - 前端界面: http://localhost:3000
   - 后端API: http://localhost:8000
   - API文档: http://localhost:8000/docs

## 📋 系统要求

### 硬件要求
- CPU: 至少2核心
- 内存: 最少4GB，推荐8GB以上
- 存储: 至少2GB可用空间
- 网络: 首次启动需要下载AI模型

### 软件要求
- Python 3.8+ (推荐3.9或3.10)
- Node.js 16+ 
- npm 或 yarn
- Git (可选，用于克隆代码)

### 操作系统支持
- ✅ Windows 10/11
- ✅ macOS 10.15+
- ✅ Ubuntu 18.04+
- ✅ CentOS 7+

## 🔧 详细安装步骤

### Windows 系统

1. **安装Python**
   - 从 https://python.org 下载Python 3.9+
   - 安装时勾选"Add Python to PATH"

2. **安装Node.js**
   - 从 https://nodejs.org 下载LTS版本
   - 使用默认设置安装

3. **下载项目代码**
   ```bash
   git clone <repository-url>
   cd medical-rag-system
   ```

4. **创建虚拟环境 (推荐)**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

5. **安装依赖并启动**
   ```bash
   python main.py
   ```

### macOS 系统

1. **安装Homebrew**
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **安装Python和Node.js**
   ```bash
   brew install python@3.9 node
   ```

3. **下载并安装**
   ```bash
   git clone <repository-url>
   cd medical-rag-system
   python3 -m venv venv
   source venv/bin/activate
   python main.py
   ```

### Ubuntu/Debian 系统

1. **更新系统包**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **安装Python和Node.js**
   ```bash
   sudo apt install python3.9 python3-pip python3-venv nodejs npm -y
   ```

3. **下载并安装**
   ```bash
   git clone <repository-url>
   cd medical-rag-system
   python3 -m venv venv
   source venv/bin/activate
   python main.py
   ```

## 🐳 Docker 部署

### 创建Dockerfile (后端)

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY start_backend.py .

EXPOSE 8000

CMD ["python", "start_backend.py"]
```

### 创建docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./uploads:/app/uploads
      - ./chroma_db:/app/chroma_db
    environment:
      - PYTHONPATH=/app

  frontend:
    image: node:16-alpine
    working_dir: /app
    volumes:
      - ./frontend:/app
    ports:
      - "3000:3000"
    command: sh -c "npm install && npm run dev"
    depends_on:
      - backend
```

### 启动Docker容器

```bash
docker-compose up -d
```

## 🔧 配置优化

### 生产环境配置

1. **环境变量设置**
   ```bash
   # .env 文件
   ENVIRONMENT=production
   LOG_LEVEL=info
   MAX_UPLOAD_SIZE=100MB
   CHUNK_SIZE=1500
   CHUNK_OVERLAP=300
   ```

2. **数据库配置**
   ```python
   # backend/config.py
   CHROMA_PERSIST_DIRECTORY = "/data/chroma_db"
   UPLOAD_DIRECTORY = "/data/uploads"
   ```

3. **性能优化**
   ```python
   # 增加worker数量
   uvicorn.run("app:app", workers=4, host="0.0.0.0", port=8000)
   ```

### 安全配置

1. **CORS配置**
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:3000"],  # 生产环境指定域名
       allow_credentials=True,
       allow_methods=["GET", "POST", "DELETE"],
       allow_headers=["*"],
   )
   ```

2. **文件上传限制**
   ```python
   MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
   ALLOWED_EXTENSIONS = ['.pdf', '.txt', '.docx']
   ```

## 🔄 更新升级

### 系统更新

1. **备份数据**
   ```bash
   cp -r uploads/ uploads_backup/
   cp -r chroma_db/ chroma_db_backup/
   ```

2. **拉取最新代码**
   ```bash
   git pull origin main
   ```

3. **更新依赖**
   ```bash
   pip install -r requirements.txt --upgrade
   cd frontend && npm update
   ```

4. **重启服务**
   ```bash
   python main.py
   ```

### 数据迁移

如果需要迁移数据到新服务器：

1. **导出数据**
   ```bash
   tar -czf medical_rag_data.tar.gz uploads/ chroma_db/
   ```

2. **在新服务器导入**
   ```bash
   tar -xzf medical_rag_data.tar.gz
   ```

## 🐛 故障排除

### 常见问题

1. **端口占用**
   ```bash
   # Windows
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   
   # Linux/Mac
   lsof -i :8000
   kill -9 <PID>
   ```

2. **依赖安装失败**
   ```bash
   # 清除pip缓存
   pip cache purge
   pip install -r requirements.txt --no-cache-dir
   ```

3. **模型下载失败**
   ```bash
   # 设置镜像源
   pip install -i https://pypi.tuna.tsinghua.edu.cn/simple sentence-transformers
   ```

4. **前端构建失败**
   ```bash
   # 清除npm缓存
   npm cache clean --force
   rm -rf node_modules package-lock.json
   npm install
   ```

### 日志查看

1. **后端日志**
   ```bash
   # 后端服务会在控制台输出日志
   python start_backend.py
   ```

2. **系统性能监控**
   - 访问 http://localhost:3000/stats
   - 查看系统状态和性能指标

## 📊 监控和维护

### 性能监控

1. **系统资源监控**
   ```bash
   # Linux
   htop
   df -h
   
   # Windows
   任务管理器
   ```

2. **服务状态检查**
   ```bash
   curl http://localhost:8000/health
   ```

### 定期维护

1. **清理临时文件**
   ```bash
   # 清理上传的临时文件
   find uploads/ -type f -mtime +30 -delete
   ```

2. **数据库优化**
   ```bash
   # ChromaDB会自动优化，无需手动操作
   ```

3. **日志轮转**
   ```bash
   # 配置logrotate (Linux)
   /var/log/medical-rag/*.log {
       daily
       rotate 7
       compress
       delaycompress
   }
   ```

## 📞 技术支持

如果在部署过程中遇到问题：

1. 查看 [README.md](README.md) 了解基本使用
2. 检查 GitHub Issues 中的已知问题
3. 创建新的 Issue 描述具体问题
4. 提供系统环境信息和错误日志

---

部署愉快！🚀 