#!/usr/bin/env python3
"""
DeepSeek LLM 集成模块
"""

import os
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
import asyncio
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

class DeepSeekLLM:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化 DeepSeek LLM
        
        Args:
            api_key: DeepSeek API密钥
            base_url: DeepSeek API基础URL
        """
        # 直接写死API密钥，请替换为您的实际密钥
        self.api_key = "sk-033f2529c7e64d2594abf6c9c2d25cb7"  # 请替换为您的DeepSeek API密钥
        self.base_url = "https://api.deepseek.com"
        
        if not self.api_key or self.api_key == "sk-your-deepseek-api-key-here":
            raise ValueError("请在 backend/deepseek_llm.py 中替换为您的实际 DeepSeek API密钥")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        # 创建线程池用于异步调用
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        logger.info("DeepSeek LLM 初始化完成")
    
    def _build_medical_prompt(self, question: str, context_docs: List[str]) -> str:
        """
        构建医疗领域专用的提示词模板
        
        Args:
            question: 用户问题
            context_docs: 检索到的相关文档片段
            
        Returns:
            构建好的提示词
        """
        context = "\n\n".join([f"文档片段 {i+1}:\n{doc}" for i, doc in enumerate(context_docs)])
        
        prompt = f"""你是一个专业的医疗AI助手，请基于提供的医疗文档内容回答用户问题。

**重要提醒**：
- 你的回答仅供参考，不能替代专业医疗诊断
- 请基于提供的文档内容进行回答
- 如果文档中没有相关信息，请明确说明
- 涉及紧急情况时，建议立即就医

**相关文档内容**：
{context}

**用户问题**：{question}

**请按照以下格式回答**：
1. 首先直接回答用户的问题
2. 提供详细的医疗信息和建议
3. 说明信息来源和可靠性
4. 给出必要的医疗免责声明

**回答**："""
        
        return prompt
    
    def _build_emergency_prompt(self, question: str, context_docs: List[str]) -> str:
        """
        构建急救场景专用的提示词模板
        """
        context = "\n\n".join([f"急救文档 {i+1}:\n{doc}" for i, doc in enumerate(context_docs)])
        
        prompt = f"""你是一个专业的急救医疗AI助手。用户询问的是急救相关问题，请提供准确、清晰的急救指导。

**急救文档内容**：
{context}

**用户问题**：{question}

**请按照以下格式提供急救指导**：
## 🚨 紧急处理步骤
[列出具体操作步骤]

## ⚠️ 重要注意事项
[列出关键注意点]

## 📞 何时呼叫急救
[说明需要立即呼叫120的情况]

**重要提醒**：此信息仅供紧急参考，如情况严重请立即拨打120急救电话！

**回答**："""
        
        return prompt
    
    def _sync_generate_response(self, prompt: str, max_tokens: int = 1500) -> str:
        """
        同步生成回复（用于在线程池中执行）
        """
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",  # 使用 DeepSeek 的聊天模型
                messages=[
                    {
                        "role": "system", 
                        "content": "你是一个专业、准确、负责任的医疗AI助手。请基于提供的医疗文档内容，为用户提供专业的医疗信息和建议。"
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.3,  # 较低的温度保证回答的准确性
                top_p=0.9,
                frequency_penalty=0.1,
                presence_penalty=0.1
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"DeepSeek API调用失败: {str(e)}")
            raise
    
    async def generate_medical_answer(
        self, 
        question: str, 
        context_docs: List[str],
        question_type: str = "general"
    ) -> Dict[str, Any]:
        """
        异步生成医疗领域的回答
        
        Args:
            question: 用户问题
            context_docs: 检索到的相关文档片段
            question_type: 问题类型 ("general", "emergency", "diagnosis", "treatment")
            
        Returns:
            包含回答和元信息的字典
        """
        try:
            # 根据问题类型选择合适的提示词模板
            if question_type == "emergency" or any(word in question.lower() for word in 
                ['急救', 'cpr', '心肺复苏', '海姆立克', '中毒', '骨折', '烧伤']):
                prompt = self._build_emergency_prompt(question, context_docs)
            else:
                prompt = self._build_medical_prompt(question, context_docs)
            
            # 在线程池中异步执行同步的API调用
            loop = asyncio.get_event_loop()
            answer = await loop.run_in_executor(
                self.executor, 
                self._sync_generate_response, 
                prompt
            )
            
            # 评估回答质量和可信度
            confidence = self._evaluate_answer_confidence(answer, context_docs)
            
            return {
                "answer": answer,
                "llm_model": "deepseek-chat",
                "confidence": confidence,
                "question_type": question_type,
                "context_used": len(context_docs)
            }
            
        except Exception as e:
            logger.error(f"生成医疗回答失败: {str(e)}")
            # 降级到简单回答
            return {
                "answer": f"抱歉，AI服务暂时不可用。基于检索到的文档，这里是相关信息：\n\n{''.join(context_docs[:2])}",
                "llm_model": "fallback",
                "confidence": 0.3,
                "question_type": question_type,
                "error": str(e)
            }
    
    def _evaluate_answer_confidence(self, answer: str, context_docs: List[str]) -> float:
        """
        评估回答的可信度
        
        Args:
            answer: 生成的回答
            context_docs: 参考文档
            
        Returns:
            可信度分数 (0-1)
        """
        confidence = 0.5  # 基础分数
        
        # 基于回答长度和结构调整
        if len(answer) > 100:
            confidence += 0.1
        if any(marker in answer for marker in ['##', '**', '1.', '2.', '3.']):
            confidence += 0.1  # 结构化回答更可信
        
        # 基于文档数量调整
        confidence += min(len(context_docs) * 0.1, 0.3)
        
        # 如果包含免责声明，增加可信度
        if any(word in answer for word in ['仅供参考', '咨询医生', '就医']):
            confidence += 0.1
        
        return min(confidence, 0.95)  # 最高95%
    
    async def close(self):
        """清理资源"""
        if self.executor:
            self.executor.shutdown(wait=True)
            logger.info("DeepSeek LLM 资源清理完成")
