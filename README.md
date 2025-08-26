# 医疗知识库RAG问答系统

基于RAG (Retrieval Augmented Generation) 技术的医疗知识库问答系统，提供智能医疗咨询服务。

## 🏥 项目简介

本系统构建了一个专业的医疗知识库问答平台，具备完整的用户管理和权限控制功能。用户可以注册账户、上传医疗相关文档，系统会自动建立索引，然后用户可以通过自然语言提问获取基于文档内容的专业回答。

### 核心功能

- 👥 **用户认证系统**: JWT token认证，用户注册登录，角色权限管理
- 🛠️ **管理员后台**: 用户管理、系统监控、会话记录、操作日志
- 📚 **医疗文档管理**: 支持PDF、TXT、DOCX格式的医疗文档上传和管理
- 🔍 **智能文档索引**: 自动分割文档并建立向量索引，支持语义搜索
- 🤖 **智能问答**: 基于RAG技术，从文档中检索相关信息并生成准确回答
- 📊 **系统监控**: 实时查看系统状态、文档统计和性能指标
- 🎨 **现代化界面**: Vue 3 + Element Plus 构建的美观易用的Web界面

## 🛠 技术栈

### 后端技术
- **FastAPI**: 高性能的Python Web框架
- **SQLAlchemy**: ORM数据库操作，用户数据管理
- **JWT**: JSON Web Token用户认证
- **LangChain**: AI应用开发框架，构建RAG流程
- **ChromaDB**: 向量数据库，存储文档嵌入
- **Sentence Transformers**: 多语言文本嵌入模型
- **PyPDF2**: PDF文档解析

### 前端技术
- **Vue 3**: 现代化的JavaScript框架
- **Pinia**: Vue 3状态管理库
- **Vue Router**: 单页应用路由管理，支持路由守卫
- **Element Plus**: 基于Vue 3的组件库
- **Vite**: 快速的前端构建工具
- **Axios**: HTTP客户端，支持请求拦截
- **Marked**: Markdown渲染

### AI技术
- **多语言嵌入模型**: paraphrase-multilingual-MiniLM-L12-v2
- **向量相似度搜索**: 基于余弦相似度的语义检索
- **文档分割**: 智能文本分块，保持语义完整性

## 📦 安装部署

### 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 快速开始

1. **克隆项目**
```bash
git clone <repository-url>
cd medical-rag-system
```

2. **安装Python依赖**
```bash
pip install -r requirements.txt
```

3. **启动后端服务**
```bash
python start_backend.py
```

4. **安装前端依赖**
```bash
cd frontend
npm install
```

5. **启动前端服务**
```bash
npm run dev
```

### 访问系统

- 前端界面: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 🚀 使用指南

### 1. 用户注册和登录

1. **新用户注册**
   - 访问注册页面填写用户名、邮箱、密码
   - 系统验证信息后创建账户
   - 注册成功后跳转到登录页面

2. **用户登录**
   - 使用用户名和密码登录系统
   - 系统验证成功后生成JWT token
   - 自动跳转到主界面

3. **默认管理员账户**
   - 用户名: `admin`
   - 密码: `admin123`
   - 首次启动系统会自动创建

### 2. 系统初始化

系统启动时会自动：
- 创建用户数据库和表结构
- 加载预设的医疗知识文档
- 创建默认管理员账户

### 3. 智能问答

1. 登录后在"智能问答"页面输入医疗相关问题
2. 系统从知识库中检索相关信息
3. 获得基于文档内容的专业回答
4. 查看答案的置信度和信息来源
5. 系统自动记录用户会话历史

### 4. 文档管理

1. **上传文档**（需要登录）
   - 点击"上传文档"页面
   - 拖拽或选择医疗相关的PDF、TXT、DOCX文件
   - 系统自动处理文档并建立索引

2. **查看文档**（需要登录）
   - 在"文档管理"页面查看所有文档
   - 查看文档详情、统计信息

3. **删除文档**（管理员权限）
   - 管理员可以删除不需要的文档

### 5. 管理员后台

管理员登录后可以访问"管理后台"，包括：

1. **仪表板**
   - 查看用户统计、会话统计、系统统计
   - 查看最近活动记录

2. **用户管理**
   - 查看所有用户列表
   - 启用/禁用用户账户
   - 授予/撤销管理员权限

3. **系统日志**
   - 查看所有系统操作日志
   - 追踪用户行为和系统事件

4. **用户会话**
   - 查看所有用户的问答记录
   - 监控系统使用情况

### 6. 系统监控

1. 在"系统状态"页面查看系统运行状态
2. 监控API服务、数据库、嵌入模型状态
3. 查看文档统计和性能指标
4. 了解技术架构信息

## 🔧 配置说明

### 文档处理配置

```python
# 文本分割参数
chunk_size = 1000          # 文档片段大小
chunk_overlap = 200        # 片段重叠长度
separators = ["\n\n", "\n", "。", "！", "？"]  # 分割符

# 文件限制
max_file_size = 50 * 1024 * 1024  # 50MB
supported_formats = ['.pdf', '.txt', '.docx']
```

### 向量检索配置

```python
# 检索参数
n_results = 5              # 返回相关文档数量
similarity_threshold = 0.5 # 相似度阈值
embedding_model = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
```

## 📋 API接口

### 主要接口

**认证相关**
- `POST /register`: 用户注册
- `POST /token`: 用户登录
- `GET /users/me`: 获取当前用户信息

**文档管理**（管理员权限）
- `POST /upload-document`: 上传文档
- `GET /documents`: 获取文档列表
- `DELETE /documents/{filename}`: 删除文档

**智能问答**（需要登录）
- `POST /ask`: 提交问题获取回答

**用户管理**（管理员权限）
- `GET /users`: 获取用户列表
- `PUT /users/{user_id}/toggle-active`: 切换用户状态
- `PUT /users/{user_id}/toggle-admin`: 切换管理员权限

**管理员后台**（管理员权限）
- `GET /admin/dashboard`: 获取仪表板数据
- `GET /admin/logs`: 获取系统日志
- `GET /admin/sessions`: 获取用户会话

**系统监控**
- `GET /system/stats`: 获取系统统计（管理员权限）
- `GET /health`: 健康检查

### 请求示例

```bash
# 用户注册
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "full_name": "测试用户"
  }'

# 用户登录
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"

# 提问接口（需要认证）
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "question": "感冒有什么症状？",
    "use_uploaded_docs": true
  }'
```

## 🔒 注意事项

### 医疗免责声明

⚠️ **重要提醒**: 
- 本系统提供的医疗信息仅供参考，不能替代专业医疗建议
- 任何健康问题请及时咨询专业医生
- 不要仅依据系统回答进行自我诊断或治疗

### 数据安全

- 用户密码使用bcrypt加密存储
- JWT token有效期30分钟，自动过期
- 所有API接口都有权限验证
- 上传的文档会存储在本地服务器
- 系统记录用户操作日志，便于审计
- 建议在安全的网络环境中使用

### 权限说明

**普通用户权限**
- 注册和登录系统
- 使用智能问答功能

**管理员权限**
- 拥有普通用户所有权限
- 上传医疗文档
- 查看和管理文档列表
- 删除任意文档
- 查看系统状态和性能监控
- 查看所有用户信息
- 启用/禁用用户账户
- 授予/撤销管理员权限
- 查看系统日志和用户会话
- 访问管理员后台

### 性能优化

- 大文档建议分页上传
- 定期清理不需要的文档以节省存储空间
- 根据需要调整检索参数以平衡准确性和性能

## 🐛 常见问题

### Q: 系统启动失败怎么办？
A: 检查Python版本(3.8+)和依赖安装，确保端口8000和3000未被占用。

### Q: 文档上传失败？
A: 检查文件格式(PDF/TXT/DOCX)和大小(≤50MB)，确保文档内容清晰可读。

### Q: 回答不准确？
A: 尝试使用更具体的医疗术语提问，或上传更相关的专业文档。

### Q: 如何提高回答质量？
A: 上传高质量的医疗文档，使用详细的问题描述，定期更新知识库。

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目：

1. Fork项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 项目Issues: [GitHub Issues](https://github.com/username/medical-rag-system/issues)
- 邮箱: your-email@example.com

---

**医疗知识库RAG问答系统** - 让医疗知识更易获取 🏥💡 