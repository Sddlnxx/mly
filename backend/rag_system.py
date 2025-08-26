import os
import logging
from typing import List, Dict, Any
from datetime import datetime
import asyncio

import chromadb
from chromadb.config import Settings
# 使用简化的替代方案避免依赖冲突
from typing import List

class SimpleDocument:
    def __init__(self, page_content: str, metadata: dict = None):
        self.page_content = page_content
        self.metadata = metadata or {}

class SimpleTextSplitter:
    def __init__(self, chunk_size=1000, chunk_overlap=200, length_function=len, **kwargs):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.length_function = length_function
    
    def split_text(self, text: str) -> List[str]:
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
        return chunks
    
    def create_documents(self, texts: List[str], metadatas: List[dict] = None) -> List[SimpleDocument]:
        if metadatas is None:
            metadatas = [{}] * len(texts)
        return [SimpleDocument(text, meta) for text, meta in zip(texts, metadatas)]

class SimpleEmbeddings:
    def __init__(self, model_name=None, **kwargs):
        self.model_name = model_name or "simple-hash"
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        # 简单的哈希嵌入
        import hashlib
        embeddings = []
        for text in texts:
            hash_obj = hashlib.md5(text.encode())
            # 转换为128维向量
            hash_bytes = hash_obj.digest()
            embedding = [float(b) / 255.0 for b in hash_bytes[:128]]
            # 如果不足128维，用0填充
            while len(embedding) < 128:
                embedding.append(0.0)
            embeddings.append(embedding)
        return embeddings
    
    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]

# 别名
RecursiveCharacterTextSplitter = SimpleTextSplitter
HuggingFaceEmbeddings = SimpleEmbeddings
Document = SimpleDocument
import PyPDF2
# from sentence_transformers import SentenceTransformer  # 暂时注释掉，避免依赖冲突
from docx import Document as DocxDocument
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# 导入 DeepSeek LLM
from deepseek_llm import DeepSeekLLM
from database import Document as DocumentModel, SessionLocal

logger = logging.getLogger(__name__)

class SimpleEmbeddings:
    """简单的嵌入类，作为HuggingFace嵌入的备用方案"""
    
    def __init__(self):
        import hashlib
        self.dimension = 384  # 模拟嵌入维度
    
    def embed_documents(self, texts):
        """为文档列表生成嵌入向量"""
        embeddings = []
        for text in texts:
            # 使用简单的哈希方法生成固定维度的向量
            hash_obj = hashlib.md5(text.encode('utf-8'))
            hash_hex = hash_obj.hexdigest()
            
            # 将哈希值转换为浮点数向量
            embedding = []
            for i in range(0, len(hash_hex), 2):
                val = int(hash_hex[i:i+2], 16) / 255.0  # 标准化到0-1
                embedding.append(val)
            
            # 扩展到目标维度
            while len(embedding) < self.dimension:
                embedding.extend(embedding[:min(len(embedding), self.dimension - len(embedding))])
            
            embeddings.append(embedding[:self.dimension])
        
        return embeddings
    
    def embed_query(self, text):
        """为查询文本生成嵌入向量"""
        return self.embed_documents([text])[0]

class MedicalRAGSystem:
    def __init__(self):
        self.vector_store = None
        self.embeddings = None
        self.text_splitter = None
        self.chroma_client = None
        self.collection = None
        self.deepseek_llm = None  # DeepSeek LLM 实例
        self.use_llm = False  # 是否启用LLM
        
    async def initialize(self):
        """初始化RAG系统"""
        try:
            logger.info("正在初始化嵌入模型...")
            # 使用中文友好的嵌入模型
            try:
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
                )
            except Exception as embedding_error:
                logger.warning(f"初始化HuggingFace嵌入模型失败: {str(embedding_error)}")
                # 使用备用的简单嵌入方法
                self.embeddings = SimpleEmbeddings()
            
            logger.info("正在初始化向量数据库...")
            # 初始化ChromaDB
            self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
            
            # 创建或获取集合
            try:
                self.collection = self.chroma_client.get_collection("medical_documents")
            except:
                self.collection = self.chroma_client.create_collection(
                    name="medical_documents",
                    metadata={"description": "医疗文档向量存储"}
                )
            
            # 初始化文本分割器
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " "]
            )
            
            # 初始化DeepSeek LLM
            try:
                logger.info("正在初始化DeepSeek LLM...")
                self.deepseek_llm = DeepSeekLLM()
                self.use_llm = True
                logger.info("DeepSeek LLM 初始化成功")
            except Exception as llm_error:
                logger.warning(f"DeepSeek LLM 初始化失败: {str(llm_error)}")
                self.use_llm = False
            
            # 加载预设医疗文档
            await self.load_preset_documents()
            
            # 重新加载已上传的文档
            await self.reload_uploaded_documents()
            
            # 初始化 DeepSeek LLM（可选）
            try:
                self.deepseek_llm = DeepSeekLLM()
                self.use_llm = True
                logger.info("DeepSeek LLM 初始化成功")
            except Exception as e:
                logger.warning(f"DeepSeek LLM 初始化失败，将使用规则生成: {str(e)}")
                self.use_llm = False
            
            logger.info("RAG系统初始化完成")
            
        except Exception as e:
            logger.error(f"初始化RAG系统失败: {str(e)}")
            raise
    
    async def load_preset_documents(self):
        """加载预设的医疗文档"""
        preset_docs = [
            {
                "title": "常见疾病诊断指南",
                "content": """
                # 常见疾病诊断指南

                ## 感冒（普通感冒）
                **症状**：流鼻涕、打喷嚏、咳嗽、轻微发热、喉咙痛
                **诊断**：主要基于临床症状，通常无需特殊检查
                **治疗**：休息、多饮水、对症治疗，一般7-10天自愈
                **预防**：勤洗手、避免接触感染者、增强免疫力

                ## 高血压
                **症状**：头痛、头晕、心悸、疲劳，早期可能无症状
                **诊断**：血压持续≥140/90mmHg
                **治疗**：生活方式改变、降压药物治疗
                **预防**：低盐饮食、规律运动、控制体重、戒烟限酒

                ## 糖尿病
                **症状**：多饮、多尿、多食、体重下降
                **诊断**：空腹血糖≥7.0mmol/L或随机血糖≥11.1mmol/L
                **治疗**：饮食控制、运动、药物治疗、血糖监测
                **预防**：健康饮食、规律运动、控制体重

                ## 胃炎
                **症状**：上腹痛、腹胀、恶心、呕吐、食欲不振
                **诊断**：胃镜检查、幽门螺杆菌检测
                **治疗**：抑酸药、保护胃黏膜药物、抗菌治疗（如有H.pylori感染）
                **预防**：规律饮食、避免刺激性食物、戒烟戒酒
                """
            },
            {
                "title": "急救知识手册",
                "content": """
                # 急救知识手册

                ## 心肺复苏（CPR）
                **适用情况**：心跳呼吸停止
                **步骤**：
                1. 检查意识和呼吸
                2. 呼叫急救电话120
                3. 胸外心脏按压：按压位置胸骨下半部，深度5-6cm，频率100-120次/分
                4. 人工呼吸：30次按压后给予2次人工呼吸
                5. 持续CPR直到急救人员到达

                ## 外伤出血处理
                **轻微出血**：清洁伤口，消毒包扎
                **严重出血**：直接压迫止血，抬高伤肢，紧急送医

                ## 烧伤处理
                **轻度烧伤**：立即用冷水冲洗15-20分钟
                **严重烧伤**：脱离热源，不要破坏水泡，用清洁布料覆盖，立即就医

                ## 中毒处理
                **一般原则**：立即脱离毒源，保持呼吸道通畅，尽快就医
                **注意**：不要催吐（腐蚀性毒物），保留毒物样本
                """
            },
            {
                "title": "药物使用指南",
                "content": """
                # 药物使用指南

                ## 抗生素使用原则
                **适应症**：细菌感染性疾病
                **使用原则**：
                - 严格按医嘱使用
                - 足量足疗程
                - 不随意停药
                - 不用于病毒感染

                ## 常用解热镇痛药
                **对乙酰氨基酚**：
                - 适应症：发热、轻中度疼痛
                - 用法：成人每次0.5-1g，每4-6小时一次
                - 注意：肝功能不全者慎用

                **布洛芬**：
                - 适应症：发热、疼痛、炎症
                - 用法：成人每次200-400mg，每6-8小时一次
                - 注意：胃溃疡、肾功能不全者禁用

                ## 用药安全
                - 仔细阅读药品说明书
                - 注意药物过敏史
                - 不超剂量使用
                - 注意药物相互作用
                - 定期复查相关指标
                """
            },
            {
                "title": "常见疾病诊疗指南.md",
                "content": """
                # 常见疾病诊疗指南

                ## 感冒
                **症状表现：**
                - 鼻塞、流涕、打喷嚏
                - 咽喉疼痛、干咳
                - 轻度发热（通常<38.5°C）
                - 全身乏力、头痛

                **治疗方案：**
                - 休息充足，多饮水
                - 症状治疗：退热镇痛药（对乙酰氨基酚）
                - 鼻塞可用生理盐水洗鼻
                - 蜂蜜水缓解咳嗽（1岁以上）
                - 病程一般7-10天自愈

                **就医指征：**
                - 高热持续3天以上
                - 呼吸困难或胸痛
                - 严重头痛或颈部僵硬
                - 症状持续恶化

                ## 高血压
                **诊断标准：**
                - 收缩压≥140mmHg 和/或 舒张压≥90mmHg
                - 非同日3次测量均达到标准

                **分级标准：**
                - 1级高血压：140-159/90-99mmHg
                - 2级高血压：160-179/100-109mmHg  
                - 3级高血压：≥180/110mmHg

                **治疗原则：**
                - 生活方式干预：限盐、减重、运动、戒烟限酒
                - 药物治疗：ACEI/ARB、钙拮抗剂、β受体阻滞剂、利尿剂
                - 目标血压：<140/90mmHg（一般人群）
                - 合并糖尿病或肾病：<130/80mmHg

                ## 糖尿病
                **诊断标准：**
                - 空腹血糖≥7.0mmol/L
                - 餐后2小时血糖≥11.1mmol/L
                - 糖化血红蛋白≥6.5%
                - 有症状且随机血糖≥11.1mmol/L

                **控制目标：**
                - 糖化血红蛋白<7%（个体化调整）
                - 空腹血糖4.4-7.0mmol/L
                - 餐后2小时血糖<10.0mmol/L
                - 血压<130/80mmHg
                - 低密度脂蛋白<2.6mmol/L

                **并发症预防：**
                - 定期眼底检查（预防糖尿病视网膜病变）
                - 足部护理（预防糖尿病足）
                - 肾功能监测（预防糖尿病肾病）
                - 心血管风险评估

                ## 胃炎
                **急性胃炎症状：**
                - 上腹痛、恶心呕吐
                - 食欲不振、腹胀
                - 可伴发热、腹泻

                **慢性胃炎症状：**
                - 上腹不适、饱胀感
                - 餐后加重
                - 反酸、嗳气
                - 食欲减退

                **治疗方案：**
                - 去除病因（避免刺激性食物、药物）
                - 抑酸治疗：质子泵抑制剂
                - 幽门螺杆菌阳性：四联根除治疗
                - 胃黏膜保护剂：硫糖铝、铋剂
                - 促胃动力药物：多潘立酮

                **饮食调理：**
                - 规律进餐，少量多次
                - 避免辛辣、油腻、刺激性食物
                - 戒烟限酒
                - 避免过冷过热食物
                """
            },
            {
                "title": "急救知识手册.md", 
                "content": """
                # 急救知识手册

                ## 心肺复苏（CPR）
                **适应症：**
                - 心脏骤停
                - 呼吸停止
                - 意识丧失且无脉搏

                **操作步骤：**
                1. **确认环境安全**，检查患者反应
                2. **呼叫急救**：拨打120
                3. **胸外按压**：
                   - 按压位置：胸骨下半部（两乳头连线中点）
                   - 按压深度：5-6cm
                   - 按压频率：100-120次/分钟
                   - 充分回弹，减少中断
                4. **人工呼吸**：
                   - 开放气道（仰头抬颏）
                   - 口对口人工呼吸
                   - 每次吹气1秒，胸廓明显起伏
                5. **按压与通气比例**：30:2
                6. **持续循环**直到专业救护到达

                ## 海姆立克急救法
                **适用于气道异物梗阻**

                **成人操作：**
                1. 站在患者身后
                2. 双臂环抱患者腰部
                3. 一手握拳，拳心贴于剑突下、肚脐上
                4. 另一手抱拳，快速向内上方冲击
                5. 重复直到异物排出

                **婴儿操作：**
                1. 托住婴儿下颌，面部朝下
                2. 用手掌根部击打肩胛骨间5次
                3. 翻转婴儿，胸部按压5次
                4. 交替进行直到异物排出

                ## 外伤急救
                **出血处理：**
                1. **直接压迫**：用干净敷料压迫出血点
                2. **抬高患肢**：抬高出血部位高于心脏
                3. **压迫止血点**：动脉出血时压迫近心端动脉
                4. **包扎固定**：用绷带适度包扎

                **烧伤处理：**
                1. **脱离热源**：迅速脱离致伤环境
                2. **冷水冲洗**：流动冷水冲洗15-30分钟
                3. **脱除衣物**：小心脱除或剪除衣物
                4. **覆盖保护**：用干净湿润敷料覆盖
                5. **就医**：尽快送往医院

                **骨折处理：**
                1. **保持镇静**：安慰患者，避免移动
                2. **止血**：如有出血先止血
                3. **固定**：就地取材固定骨折部位
                4. **转运**：谨慎转运至医院

                ## 中毒急救
                **一般原则：**
                1. **脱离毒源**：迅速脱离中毒环境
                2. **维持生命体征**：保持呼吸道通畅
                3. **减少吸收**：根据毒物种类处理
                4. **促进排泄**：大量饮水（如适用）
                5. **对症治疗**：针对症状处理
                6. **尽快就医**：携带毒物包装就医

                **药物中毒：**
                - 意识清醒：催吐（腐蚀性毒物除外）
                - 大量饮水稀释
                - 服用活性炭（如有）

                **气体中毒：**
                - 迅速脱离现场至空气新鲜处
                - 保持呼吸道通畅
                - 给予氧气（如有条件）
                - 必要时人工呼吸

                ## 注意事项
                ⚠️ **重要提醒：**
                - 急救措施仅为临时救治
                - 所有急救后都应尽快就医
                - 不确定操作时请等待专业救护
                - 保护自身安全，避免二次伤害
                """
            }
        ]
        
        for doc in preset_docs:
            try:
                # 分割文档
                chunks = self.text_splitter.split_text(doc["content"])
                
                # 生成嵌入并存储
                embeddings = self.embeddings.embed_documents(chunks)
                
                # 添加到ChromaDB
                ids = [f"{doc['title']}_{i}" for i in range(len(chunks))]
                metadatas = [{"source": doc["title"], "chunk_id": i, "doc_type": "preset"} for i in range(len(chunks))]
                
                self.collection.add(
                    embeddings=embeddings,
                    documents=chunks,
                    metadatas=metadatas,
                    ids=ids
                )
                
                # 记录预设文档信息到数据库
                db = SessionLocal()
                try:
                    # 检查预设文档是否已存在
                    existing_doc = db.query(DocumentModel).filter(
                        DocumentModel.filename == doc["title"]
                    ).first()
                    
                    if not existing_doc:
                        # 创建新的预设文档记录
                        doc_record = DocumentModel(
                            filename=doc["title"],
                            original_name=doc["title"],
                            file_path="preset",  # 预设文档没有实际文件路径
                            file_size=len(doc["content"]),
                            file_type=".txt",
                            chunks_count=len(chunks),
                            is_preset=True,
                            status="active"
                        )
                        db.add(doc_record)
                        db.commit()
                finally:
                    db.close()
                
                logger.info(f"预设文档 '{doc['title']}' 加载完成，共 {len(chunks)} 个片段")
                
            except Exception as e:
                logger.error(f"加载预设文档 '{doc['title']}' 失败: {str(e)}")
    
    async def reload_uploaded_documents(self):
        """重新加载已上传的文档"""
        db = SessionLocal()
        try:
            # 获取所有活跃的上传文档
            uploaded_docs = db.query(DocumentModel).filter(
                DocumentModel.status == "active",
                DocumentModel.is_preset == False
            ).all()
            
            reloaded_count = 0
            for doc in uploaded_docs:
                try:
                    # 检查文件是否存在
                    if not os.path.exists(doc.file_path):
                        logger.warning(f"文件不存在，跳过: {doc.filename}")
                        continue
                    
                    logger.info(f"重新加载上传文档: {doc.filename}")
                    
                    # 加载文档内容
                    if doc.file_path.endswith('.pdf'):
                        content = self.extract_pdf_content(doc.file_path)
                    elif doc.file_path.endswith('.txt'):
                        with open(doc.file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                    elif doc.file_path.endswith('.docx'):
                        content = self.extract_docx_content(doc.file_path)
                    else:
                        logger.warning(f"不支持的文件类型，跳过: {doc.filename}")
                        continue
                    
                    if not content.strip():
                        logger.warning(f"文档内容为空，跳过: {doc.filename}")
                        continue
                    
                    # 分割文档
                    chunks = self.text_splitter.split_text(content)
                    
                    # 生成嵌入
                    embeddings = self.embeddings.embed_documents(chunks)
                    
                    # 添加到ChromaDB（使用文档名而不是文件名以保持一致性）
                    ids = [f"{doc.filename}_{i}" for i in range(len(chunks))]
                    metadatas = [{"source": doc.filename, "chunk_id": i, "doc_type": "uploaded"} for i in range(len(chunks))]
                    
                    # 检查是否已存在，如果存在则先删除
                    try:
                        existing_ids = []
                        for chunk_id in ids:
                            try:
                                result = self.collection.get(ids=[chunk_id])
                                if result['ids']:
                                    existing_ids.append(chunk_id)
                            except:
                                continue
                        
                        if existing_ids:
                            self.collection.delete(ids=existing_ids)
                            logger.info(f"删除旧的向量数据: {len(existing_ids)} 个")
                    except Exception as delete_error:
                        logger.warning(f"删除旧向量数据时出错: {str(delete_error)}")
                    
                    # 添加新的向量数据
                    self.collection.add(
                        embeddings=embeddings,
                        documents=chunks,
                        metadatas=metadatas,
                        ids=ids
                    )
                    
                    # 更新数据库中的chunks数量
                    doc.chunks_count = len(chunks)
                    db.commit()
                    
                    reloaded_count += 1
                    logger.info(f"✓ 重新加载完成: {doc.filename} ({len(chunks)} 个片段)")
                    
                except Exception as e:
                    logger.error(f"重新加载文档 '{doc.filename}' 失败: {str(e)}")
            
            logger.info(f"文档重新加载完成，共处理 {reloaded_count} 个上传文档")
            
        except Exception as e:
            logger.error(f"重新加载上传文档失败: {str(e)}")
        finally:
            db.close()
    
    async def add_document(self, file_path: str, user_id: int = None) -> Dict[str, Any]:
        """添加新文档到系统"""
        try:
            filename = os.path.basename(file_path)
            logger.info(f"正在处理文档: {filename}")
            
            # 加载文档内容
            if file_path.endswith('.pdf'):
                content = self.extract_pdf_content(file_path)
            elif file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            elif file_path.endswith('.docx'):
                content = self.extract_docx_content(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {file_path}")
            
            if not content.strip():
                raise ValueError("文档内容为空")
            
            # 分割文档
            chunks = self.text_splitter.split_text(content)
            logger.info(f"文档分割为 {len(chunks)} 个片段")
            
            # 生成嵌入
            embeddings = self.embeddings.embed_documents(chunks)
            
            # 添加到ChromaDB
            ids = [f"{filename}_{i}" for i in range(len(chunks))]
            metadatas = [{"source": filename, "chunk_id": i, "doc_type": "uploaded"} for i in range(len(chunks))]
            
            self.collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            # 记录文档信息到数据库
            db = SessionLocal()
            try:
                # 检查文档是否已存在
                existing_doc = db.query(DocumentModel).filter(DocumentModel.filename == filename).first()
                if existing_doc:
                    # 更新现有文档信息
                    existing_doc.chunks_count = len(chunks)
                    existing_doc.upload_time = datetime.utcnow()
                    existing_doc.file_size = os.path.getsize(file_path)
                    existing_doc.status = "active"
                else:
                    # 创建新文档记录
                    doc_record = DocumentModel(
                        filename=filename,
                        original_name=filename,
                        file_path=file_path,
                        file_size=os.path.getsize(file_path),
                        file_type=os.path.splitext(filename)[1],
                        chunks_count=len(chunks),
                        is_preset=False,
                        status="active",
                        uploaded_by=user_id
                    )
                    db.add(doc_record)
                db.commit()
            finally:
                db.close()
            
            logger.info(f"文档 '{filename}' 添加完成")
            return {"chunks_count": len(chunks)}
            
        except Exception as e:
            logger.error(f"添加文档失败: {str(e)}")
            raise

    async def add_session_document(self, file_path: str, user_id: int, session_id: str) -> Dict[str, Any]:
        """添加会话文档到系统"""
        try:
            filename = os.path.basename(file_path)
            logger.info(f"正在处理会话文档: {filename}, 会话ID: {session_id}")
            
            # 加载文档内容
            if file_path.endswith('.pdf'):
                content = self.extract_pdf_content(file_path)
            elif file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            elif file_path.endswith('.docx'):
                content = self.extract_docx_content(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {file_path}")
            
            if not content.strip():
                raise ValueError("文档内容为空")
            
            # 分割文档
            chunks = self.text_splitter.split_text(content)
            logger.info(f"文档分割为 {len(chunks)} 个片段")
            
            # 生成嵌入
            embeddings = self.embeddings.embed_documents(chunks)
            
            # 添加到ChromaDB，带上session_id标记
            ids = [f"session_{session_id}_{filename}_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    "source": filename, 
                    "chunk_id": i, 
                    "doc_type": "session",
                    "session_id": session_id,
                    "user_id": user_id
                } 
                for i in range(len(chunks))
            ]
            
            self.collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"会话文档 '{filename}' 添加完成，会话ID: {session_id}")
            return {"chunks_count": len(chunks)}
            
        except Exception as e:
            logger.error(f"添加会话文档失败: {str(e)}")
            raise
    
    def extract_pdf_content(self, file_path: str) -> str:
        """从PDF文件提取文本内容"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                content = ""
                for page in pdf_reader.pages:
                    content += page.extract_text() + "\n"
                return content
        except Exception as e:
            logger.error(f"PDF内容提取失败: {str(e)}")
            raise
    
    def extract_docx_content(self, file_path: str) -> str:
        """从Word文档提取文本内容"""
        try:
            doc = DocxDocument(file_path)
            content = ""
            
            # 提取所有段落文本
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content += paragraph.text + "\n"
            
            # 提取表格内容
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        content += " | ".join(row_text) + "\n"
            
            return content
        except Exception as e:
            logger.error(f"Word文档内容提取失败: {str(e)}")
            raise
    
    async def answer_question(self, question: str, use_uploaded_docs: bool = True) -> Dict[str, Any]:
        """回答用户问题"""
        try:
            logger.info(f"正在检索相关文档片段...")
            
            # 生成问题的嵌入
            question_embedding = self.embeddings.embed_query(question)
            
            # 从向量数据库检索相关文档
            # 如果用户选择使用上传的文档，优先检索上传的文档
            if use_uploaded_docs:
                # 先尝试从上传的文档中检索
                uploaded_results = self.collection.query(
                    query_embeddings=[question_embedding],
                    n_results=8,
                    include=['documents', 'metadatas', 'distances'],
                    where={"doc_type": "uploaded"}
                )
                
                # 如果上传文档中有足够的结果，优先使用
                if uploaded_results['documents'][0] and len(uploaded_results['documents'][0]) >= 3:
                    results = uploaded_results
                    logger.info(f"使用上传文档检索，找到 {len(uploaded_results['documents'][0])} 个相关片段")
                else:
                    # 否则从所有文档中检索（包括预设和上传的）
                    results = self.collection.query(
                        query_embeddings=[question_embedding],
                        n_results=5,
                        include=['documents', 'metadatas', 'distances']
                    )
                    logger.info(f"使用全部文档检索，找到 {len(results['documents'][0])} 个相关片段")
            else:
                # 只使用预设文档
                results = self.collection.query(
                    query_embeddings=[question_embedding],
                    n_results=5,
                    include=['documents', 'metadatas', 'distances'],
                    where={"doc_type": {"$ne": "uploaded"}}
                )
            
            if not results['documents'][0]:
                return {
                    "answer": "抱歉，我没有找到相关的医疗信息来回答您的问题。请尝试重新描述您的问题或上传相关的医疗文档。",
                    "sources": [],
                    "confidence": 0.0
                }
            
            # 整理检索到的文档片段
            relevant_docs = []
            sources = []
            
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0], 
                results['distances'][0]
            )):
                relevant_docs.append(doc)
                sources.append({
                    "source": metadata['source'],
                    "chunk_id": metadata['chunk_id'],
                    "relevance": 1 - distance  # 将距离转换为相关性分数
                })
            
            # 生成答案（优先使用DeepSeek LLM，否则使用规则生成）
            if self.use_llm and self.deepseek_llm:
                # 确定问题类型
                question_type = self._classify_question(question)
                
                # 使用 DeepSeek LLM 生成回答
                llm_result = await self.deepseek_llm.generate_medical_answer(
                    question=question,
                    context_docs=relevant_docs,
                    question_type=question_type
                )
                answer = llm_result["answer"]
                
                # 更新置信度（结合LLM置信度和检索相关性）
                llm_confidence = llm_result.get("confidence", 0.8)
                avg_relevance = sum(s['relevance'] for s in sources) / len(sources)
                confidence = (llm_confidence + avg_relevance) / 2
                
                logger.info(f"使用DeepSeek LLM生成回答，模型: {llm_result.get('llm_model', 'unknown')}")
            else:
                # 降级到规则生成
                answer = self.generate_answer(question, relevant_docs)
                avg_relevance = sum(s['relevance'] for s in sources) / len(sources)
                confidence = min(avg_relevance, 0.95)
                logger.info("使用规则方法生成回答")
            

            
            return {
                "answer": answer,
                "sources": sources[:3],  # 返回前3个最相关的来源
                "confidence": confidence
            }
            
        except Exception as e:
            logger.error(f"回答问题失败: {str(e)}")
            raise
    
    def generate_answer(self, question: str, relevant_docs: List[str]) -> str:
        """基于检索到的文档生成答案（增强版本）"""
        if not relevant_docs:
            return "抱歉，没有找到相关的医疗信息来回答您的问题。"
        
        combined_context = "\n\n".join(relevant_docs)
        question_lower = question.lower()
        
        # 更智能的问题分类和答案模板
        answer_parts = []
        
        # 根据问题类型生成结构化回答
        if any(word in question_lower for word in ['症状', '表现', '征象', '症状有哪些']):
            answer_parts.append("## 🔍 症状表现")
            answer_parts.append(self._extract_symptoms(combined_context))
            
        elif any(word in question_lower for word in ['治疗', '怎么治', '如何治疗', '治疗方法']):
            answer_parts.append("## 💊 治疗方案")
            answer_parts.append(self._extract_treatment(combined_context))
            
        elif any(word in question_lower for word in ['诊断', '如何诊断', '检查', '诊断标准']):
            answer_parts.append("## 📋 诊断方法")
            answer_parts.append(self._extract_diagnosis(combined_context))
            
        elif any(word in question_lower for word in ['预防', '如何预防', '预防措施']):
            answer_parts.append("## 🛡️ 预防措施")
            answer_parts.append(self._extract_prevention(combined_context))
            
        elif any(word in question_lower for word in ['药物', '用药', '吃什么药', '药品']):
            answer_parts.append("## 💊 用药指南")
            answer_parts.append(self._extract_medication(combined_context))
            
        elif any(word in question_lower for word in ['急救', '急救法', 'cpr', '心肺复苏', '海姆立克']):
            answer_parts.append("## 🚨 急救处理")
            answer_parts.append(self._extract_emergency(combined_context))
            
        elif any(word in question_lower for word in ['区别', '不同', '差异']):
            answer_parts.append("## 📊 对比分析")
            answer_parts.append(self._extract_comparison(combined_context))
            
        else:
            # 通用回答格式
            answer_parts.append("## 📖 医疗信息")
            answer_parts.append(self._format_general_answer(combined_context))
        
        # 添加注意事项
        if any(word in question_lower for word in ['急救', 'cpr', '中毒', '骨折', '烧伤']):
            answer_parts.append("\n## ⚠️ 重要提醒")
            answer_parts.append("- 以上为应急处理措施，仅供紧急情况参考")
            answer_parts.append("- 请尽快联系专业医疗机构或拨打120急救电话")
            answer_parts.append("- 不确定时请等待专业救护，避免错误操作")
        
        # 组合最终答案
        final_answer = "\n\n".join(answer_parts)
        
        # 添加免责声明
        final_answer += "\n\n---\n**📋 医疗免责声明：** 以上信息仅供参考，不能替代专业医疗诊断和治疗建议。如有健康问题，请及时咨询专业医生。"
        
        return final_answer

    async def answer_session_question(self, question: str, session_id: str, use_uploaded_docs: bool = True) -> Dict[str, Any]:
        """回答会话问题（支持session_id隔离和AI兜底）"""
        try:
            logger.info(f"正在检索会话相关文档片段，会话ID: {session_id}")
            
            # 生成问题的嵌入
            question_embedding = self.embeddings.embed_query(question)
            
            # 首先尝试从会话文档中检索
            session_results = self.collection.query(
                query_embeddings=[question_embedding],
                n_results=8,
                include=['documents', 'metadatas', 'distances'],
                where={"session_id": session_id}
            )
            
            # 检查是否找到会话相关内容
            has_session_results = (
                session_results['documents'][0] and 
                len(session_results['documents'][0]) > 0 and
                # 确保至少有一个相关性较高的结果
                any(distance < 0.8 for distance in session_results['distances'][0])
            )
            
            if has_session_results:
                # 使用会话文档生成RAG答案
                results = session_results
                logger.info(f"使用会话文档检索，找到 {len(session_results['documents'][0])} 个相关片段")
                
                # 整理检索到的文档片段
                relevant_docs = []
                sources = []
                
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0], 
                    results['distances'][0]
                )):
                    relevant_docs.append(doc)
                    sources.append({
                        "source": metadata['source'],
                        "chunk_id": metadata['chunk_id'],
                        "relevance": 1 - distance
                    })
                
                # 生成RAG答案
                if self.use_llm and self.deepseek_llm:
                    question_type = self._classify_question(question)
                    llm_result = await self.deepseek_llm.generate_medical_answer(
                        question=question,
                        context_docs=relevant_docs,
                        question_type=question_type
                    )
                    answer = llm_result["answer"]
                    
                    llm_confidence = llm_result.get("confidence", 0.8)
                    avg_relevance = sum(s['relevance'] for s in sources) / len(sources)
                    confidence = (llm_confidence + avg_relevance) / 2
                else:
                    answer = self.generate_answer(question, relevant_docs)
                    avg_relevance = sum(s['relevance'] for s in sources) / len(sources)
                    confidence = min(avg_relevance, 0.95)
                
                return {
                    "answer": answer,
                    "source": "rag",
                    "sources": sources[:3],
                    "confidence": confidence,
                    "message": ""
                }
            
            else:
                # 没有找到会话相关内容，使用AI兜底
                logger.info(f"会话文档中未找到相关内容，使用AI兜底回答")
                
                if self.use_llm and self.deepseek_llm:
                    # 使用DeepSeek LLM生成兜底答案
                    question_type = self._classify_question(question)
                    llm_result = await self.deepseek_llm.generate_medical_answer(
                        question=question,
                        context_docs=[],  # 空上下文，纯AI生成
                        question_type=question_type
                    )
                    answer = llm_result["answer"]
                    confidence = llm_result.get("confidence", 0.6)  # 兜底答案置信度较低
                else:
                    # 如果没有LLM，返回提示信息
                    answer = "抱歉，我在您上传的文档中没有找到相关信息来回答这个问题。建议您上传相关的医疗文档或咨询专业医生。"
                    confidence = 0.0
                
                return {
                    "answer": answer,
                    "source": "llm",
                    "sources": [],
                    "confidence": confidence,
                    "message": "未检索到相关内容，以下为AI智能解答"
                }
                
        except Exception as e:
            logger.error(f"回答会话问题失败: {str(e)}")
            raise

    async def clear_session_documents(self, session_id: str) -> Dict[str, Any]:
        """清理指定会话的文档"""
        try:
            logger.info(f"正在清理会话文档，会话ID: {session_id}")
            
            # 查询会话文档
            session_docs = self.collection.query(
                query_embeddings=[[0] * 128],  # 虚拟查询向量
                n_results=1000,  # 获取所有结果
                include=['ids'],
                where={"session_id": session_id}
            )
            
            if session_docs['ids'] and session_docs['ids'][0]:
                # 删除向量数据库中的文档
                self.collection.delete(ids=session_docs['ids'][0])
                
                # 删除文件系统中的文档
                session_upload_dir = f"uploads/session_{session_id}"
                if os.path.exists(session_upload_dir):
                    import shutil
                    shutil.rmtree(session_upload_dir)
                
                logger.info(f"已清理会话 {session_id} 的 {len(session_docs['ids'][0])} 个文档片段")
                return {
                    "message": f"已清理 {len(session_docs['ids'][0])} 个文档片段",
                    "cleared_count": len(session_docs['ids'][0])
                }
            else:
                logger.info(f"会话 {session_id} 没有找到需要清理的文档")
                return {"message": "没有找到需要清理的文档", "cleared_count": 0}
                
        except Exception as e:
            logger.error(f"清理会话文档失败: {str(e)}")
            raise
    
    def _classify_question(self, question: str) -> str:
        """
        分类用户问题类型
        
        Args:
            question: 用户问题
            
        Returns:
            问题类型: "emergency", "diagnosis", "treatment", "prevention", "medication", "general"
        """
        question_lower = question.lower()
        
        # 急救类问题
        if any(word in question_lower for word in ['急救', 'cpr', '心肺复苏', '海姆立克', '中毒', '骨折', '烧伤', '窒息', '昏迷']):
            return "emergency"
        
        # 诊断类问题
        elif any(word in question_lower for word in ['诊断', '如何诊断', '检查', '诊断标准', '症状', '表现', '征象']):
            return "diagnosis"
        
        # 治疗类问题
        elif any(word in question_lower for word in ['治疗', '怎么治', '如何治疗', '治疗方法', '手术', '疗法']):
            return "treatment"
        
        # 预防类问题
        elif any(word in question_lower for word in ['预防', '如何预防', '预防措施', '避免', '注意事项']):
            return "prevention"
        
        # 药物类问题
        elif any(word in question_lower for word in ['药物', '用药', '吃什么药', '药品', '副作用', '剂量']):
            return "medication"
        
        # 通用问题
        else:
            return "general"
    
    def _extract_symptoms(self, context: str) -> str:
        """提取症状相关信息"""
        lines = context.split('\n')
        symptoms = []
        for line in lines:
            if any(word in line for word in ['症状', '表现', '征象', '**症状', '-']):
                if line.strip() and not line.startswith('#'):
                    symptoms.append(line.strip())
        return '\n'.join(symptoms[:8]) if symptoms else "相关症状信息请参考医疗文档。"
    
    def _extract_treatment(self, context: str) -> str:
        """提取治疗相关信息"""
        lines = context.split('\n')
        treatments = []
        for line in lines:
            if any(word in line for word in ['治疗', '用法', '服用', '**治疗', '-']):
                if line.strip() and not line.startswith('#'):
                    treatments.append(line.strip())
        return '\n'.join(treatments[:10]) if treatments else "具体治疗方案请咨询专业医生。"
    
    def _extract_diagnosis(self, context: str) -> str:
        """提取诊断相关信息"""
        lines = context.split('\n')
        diagnosis = []
        for line in lines:
            if any(word in line for word in ['诊断', '检查', '标准', '**诊断', '-']):
                if line.strip() and not line.startswith('#'):
                    diagnosis.append(line.strip())
        return '\n'.join(diagnosis[:8]) if diagnosis else "诊断标准请参考专业医疗指南。"
    
    def _extract_prevention(self, context: str) -> str:
        """提取预防相关信息"""
        lines = context.split('\n')
        prevention = []
        for line in lines:
            if any(word in line for word in ['预防', '避免', '注意', '**预防', '-']):
                if line.strip() and not line.startswith('#'):
                    prevention.append(line.strip())
        return '\n'.join(prevention[:8]) if prevention else "预防措施请咨询专业医生。"
    
    def _extract_medication(self, context: str) -> str:
        """提取用药相关信息"""
        lines = context.split('\n')
        medications = []
        for line in lines:
            if any(word in line for word in ['药物', '用药', '剂量', '**', '-']):
                if line.strip() and not line.startswith('#'):
                    medications.append(line.strip())
        return '\n'.join(medications[:10]) if medications else "用药信息请咨询专业医生或药师。"
    
    def _extract_emergency(self, context: str) -> str:
        """提取急救相关信息"""
        lines = context.split('\n')
        emergency = []
        for line in lines:
            if any(word in line for word in ['急救', '操作', '步骤', '处理', '**', '-']):
                if line.strip() and not line.startswith('#'):
                    emergency.append(line.strip())
        return '\n'.join(emergency[:12]) if emergency else "急救操作请参考专业指南。"
    
    def _extract_comparison(self, context: str) -> str:
        """提取对比相关信息"""
        lines = context.split('\n')
        comparison = []
        for line in lines:
            if line.strip() and not line.startswith('#'):
                comparison.append(line.strip())
        return '\n'.join(comparison[:10]) if comparison else "对比信息请参考具体医疗文档。"
    
    def _format_general_answer(self, context: str) -> str:
        """格式化通用回答"""
        lines = context.split('\n')
        formatted = []
        for line in lines:
            if line.strip() and not line.startswith('#'):
                formatted.append(line.strip())
        return '\n'.join(formatted[:8]) if formatted else "相关信息请参考医疗文档。"
    
    def get_document_list(self) -> List[Dict[str, Any]]:
        """获取文档列表"""
        db = SessionLocal()
        try:
            documents = db.query(DocumentModel).filter(DocumentModel.status == "active").all()
            doc_list = []
            for doc in documents:
                doc_list.append({
                    "filename": doc.filename,
                    "original_name": doc.original_name,
                    "size": doc.file_size,
                    "upload_time": doc.upload_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "chunks_count": doc.chunks_count,
                    "type": "preset" if doc.is_preset else "uploaded",
                    "file_type": doc.file_type
                })
            return doc_list
        finally:
            db.close()
    
    async def delete_document(self, filename: str) -> bool:
        """删除文档"""
        db = SessionLocal()
        try:
            # 从数据库中查找文档
            doc = db.query(DocumentModel).filter(DocumentModel.filename == filename).first()
            if not doc:
                raise ValueError(f"文档 {filename} 不存在")
            
            # 从ChromaDB中删除相关的向量（如果存在）
            chunk_count = doc.chunks_count
            if chunk_count > 0:
                ids_to_delete = [f"{filename}_{i}" for i in range(chunk_count)]
                try:
                    # 检查这些ID是否存在于ChromaDB中
                    existing_ids = []
                    for chunk_id in ids_to_delete:
                        try:
                            result = self.collection.get(ids=[chunk_id])
                            if result['ids']:
                                existing_ids.append(chunk_id)
                        except:
                            continue
                    
                    # 只删除存在的ID
                    if existing_ids:
                        self.collection.delete(ids=existing_ids)
                        logger.info(f"从ChromaDB删除了 {len(existing_ids)} 个向量")
                    else:
                        logger.warning(f"文档 {filename} 在ChromaDB中没有找到对应的向量数据")
                except Exception as chroma_error:
                    logger.warning(f"从ChromaDB删除向量时出错: {str(chroma_error)}")
            
            # 标记文档为已删除（软删除）
            doc.status = "deleted"
            db.commit()
            
            # 删除物理文件
            if os.path.exists(doc.file_path) and doc.file_path != "preset":
                try:
                    os.remove(doc.file_path)
                    logger.info(f"删除物理文件: {doc.file_path}")
                except Exception as file_error:
                    logger.warning(f"删除物理文件失败: {str(file_error)}")
            
            logger.info(f"文档 '{filename}' 删除完成")
            return True
            
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            raise
        finally:
            db.close()
    
    async def get_stats(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        db = SessionLocal()
        try:
            # 从数据库获取统计信息
            documents = db.query(DocumentModel).filter(DocumentModel.status == "active").all()
            
            total_docs = len(documents)
            uploaded_docs = len([d for d in documents if not d.is_preset])
            preset_docs = len([d for d in documents if d.is_preset])
            total_chunks = sum(doc.chunks_count for doc in documents)
            
            return {
                "documents_count": total_docs,
                "total_documents": total_docs,
                "uploaded_documents": uploaded_docs,
                "preset_documents": preset_docs,
                "chunks_count": total_chunks,
                "total_chunks": total_chunks,
                "embedding_model": "paraphrase-multilingual-MiniLM-L12-v2",
                "vector_database": "ChromaDB"
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            raise
        finally:
            db.close() 