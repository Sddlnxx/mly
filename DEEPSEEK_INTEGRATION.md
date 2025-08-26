# DeepSeek LLM 集成指南

## 🚀 概述

本指南详细介绍如何在医疗知识库RAG问答系统中集成 DeepSeek 大语言模型，以提升回答质量和智能化程度。

## 🔧 集成架构

### 混合架构设计
```
用户问题 → 向量检索 → 相关文档片段 → DeepSeek LLM → 智能回答
         ↓                              ↓
     备用方案 ← 规则模板生成 ← 检测LLM不可用
```

### 核心优势
- **智能回答生成**: 基于检索内容生成自然、专业的医疗回答
- **问题类型识别**: 自动分类急救、诊断、治疗等问题类型
- **降级保护**: LLM不可用时自动切换到规则生成
- **可信度评估**: 结合LLM和检索置信度的综合评分

## 📦 安装配置

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

新增依赖包括：
- `openai>=1.0.0` - DeepSeek API 客户端
- `httpx>=0.24.0` - 异步HTTP请求支持

### 2. 获取 DeepSeek API 密钥
1. 访问 [DeepSeek 官网](https://www.deepseek.com)
2. 注册账号并获取API密钥
3. 记录API密钥和基础URL

### 3. 环境变量配置
创建 `.env` 文件（项目根目录）：
```bash
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# 其他配置
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### 4. 启动系统
```bash
# 启动后端（会自动检测并初始化DeepSeek）
python start_backend.py

# 启动前端
cd frontend && npm run dev
```

## 🎯 功能特性

### 1. 智能问题分类
系统自动识别问题类型：
- **急救类**: CPR、海姆立克、中毒处理等
- **诊断类**: 症状分析、检查标准等
- **治疗类**: 治疗方案、手术疗法等
- **预防类**: 预防措施、注意事项等
- **药物类**: 用药指南、副作用等
- **通用类**: 其他医疗相关问题

### 2. 专业提示词模板
针对不同问题类型使用专门的提示词：

#### 急救场景模板
```
你是一个专业的急救医疗AI助手。用户询问的是急救相关问题，请提供准确、清晰的急救指导。

## 🚨 紧急处理步骤
## ⚠️ 重要注意事项
## 📞 何时呼叫急救
```

#### 通用医疗模板
```
你是一个专业的医疗AI助手，请基于提供的医疗文档内容回答用户问题。

**重要提醒**：
- 你的回答仅供参考，不能替代专业医疗诊断
- 请基于提供的文档内容进行回答
- 如果文档中没有相关信息，请明确说明
```

### 3. 降级保护机制
- **自动检测**: 启动时自动检测DeepSeek可用性
- **优雅降级**: LLM不可用时切换到规则生成
- **错误处理**: API调用失败时提供备用回答
- **日志记录**: 详细记录使用的回答生成方式

### 4. 可信度评估
综合多个因素计算回答可信度：
- LLM生成的置信度
- 检索文档的相关性
- 回答结构的完整性
- 医疗免责声明的包含情况

## 🔍 API 变化

### 回答接口增强
`POST /ask` 接口返回格式保持不变，但内部逻辑升级：

```json
{
  "question": "感冒有什么症状？",
  "answer": "基于DeepSeek LLM生成的详细回答...",
  "sources": [...],
  "confidence": 0.89
}
```

### 系统状态接口
`GET /system/stats` 新增LLM状态信息：
```json
{
  "total_documents": 6,
  "llm_status": "enabled",
  "llm_model": "deepseek-chat",
  "answer_method": "llm_primary"
}
```

## 🛡️ 安全与合规

### 医疗免责声明
- 所有LLM生成的回答都包含医疗免责声明
- 强调回答仅供参考，不能替代专业医疗诊断
- 急救场景特别提醒立即呼叫120

### 数据隐私
- API密钥通过环境变量安全存储
- 不记录或缓存用户的具体医疗问题
- 遵循医疗数据处理的相关法规

### 错误处理
- 网络错误时自动重试
- API配额超限时优雅降级
- 异常情况下提供默认安全回答

## 📊 性能优化

### 异步处理
- 使用异步API调用避免阻塞
- 线程池处理并发请求
- 智能超时控制

### 缓存策略
- 可选择性启用问答缓存
- 相似问题复用之前的回答
- 定期清理过期缓存

### 资源管理
- 合理控制并发请求数量
- 监控API调用频率和成本
- 优化提示词长度降低成本

## 🔧 故障排除

### 常见问题

#### 1. DeepSeek初始化失败
```
错误: DeepSeek LLM 初始化失败，将使用规则生成
解决: 检查环境变量DEEPSEEK_API_KEY是否正确设置
```

#### 2. API调用超时
```
错误: DeepSeek API调用失败: timeout
解决: 检查网络连接，或增加超时时间配置
```

#### 3. API配额超限
```
错误: API quota exceeded
解决: 系统会自动降级到规则生成，或联系DeepSeek增加配额
```

### 调试模式
启用详细日志：
```bash
export LOG_LEVEL=DEBUG
python start_backend.py
```

## 🚀 未来扩展

### 可能的改进方向
1. **多模型支持**: 集成多个LLM提供商
2. **上下文记忆**: 支持多轮对话上下文
3. **个性化回答**: 基于用户历史优化回答
4. **实时学习**: 从用户反馈中持续改进

### LangChain集成
未来可以利用LangChain的高级功能：
```python
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

# 支持多轮对话的完整RAG链
conversation_chain = ConversationalRetrievalChain.from_llm(
    llm=deepseek_llm,
    retriever=vector_store.as_retriever(),
    memory=ConversationBufferMemory()
)
```

## 📞 支持与反馈

如有问题或建议，请通过以下方式联系：
- 项目Issues: GitHub Issues
- 技术文档: 详见README.md
- 医疗免责: 请遵循相关医疗法规

---

**注意**: DeepSeek LLM集成后，系统将提供更智能的医疗问答体验，但仍需强调所有回答仅供参考，不能替代专业医疗诊断和治疗。
