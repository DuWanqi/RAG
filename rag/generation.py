import requests
import json
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class AnswerGenerator:
    """
    答案生成器，基于检索到的文档生成答案
    """

    def __init__(self):
        """
        初始化生成器，使用OpenRouter API
        """
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.model = os.getenv("OPENROUTER_MODEL", "mistralai/mistral-7b-instruct:free")
        
        if not self.api_key or self.api_key == "your_openrouter_api_key_here":
            raise ValueError("请在.env文件中配置有效的OpenRouter API密钥")

    def generate_answer(self, query: str, retrieved_docs: List[Dict[str, Any]], max_length: int = 512) -> str:
        """
        根据查询和检索到的文档生成答案
        
        Args:
            query: 查询文本
            retrieved_docs: 检索到的文档列表
            max_length: 生成文本的最大长度（此参数在API调用中可能不直接使用）
            
        Returns:
            生成的答案
        """
        # 构建上下文
        context = "\n\n".join([doc['content'] for doc in retrieved_docs])
        
        # 构建提示词
        prompt = f"""基于以下文档内容回答问题。如果文档内容不包含相关信息，请说明无法根据提供的文档回答问题。

文档内容:
{context}

问题: {query}

答案:"""
        
        # 准备API请求
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        try:
            # 发送API请求
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data
            )
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            answer = result['choices'][0]['message']['content'].strip()
            
            return answer
            
        except requests.exceptions.RequestException as e:
            if response.status_code == 401:
                return "API调用出错: API密钥无效或未配置，请检查.env文件中的OPENROUTER_API_KEY设置"
            elif response.status_code == 403:
                return "API调用出错: API访问被拒绝，请检查您的OpenRouter账户和订阅"
            else:
                return f"API调用出错: {str(e)}"
        except KeyError as e:
            return f"API响应格式错误: {str(e)}"

    def generate_answer_with_citation(self, query: str, retrieved_docs: List[Dict[str, Any]], max_length: int = 512) -> Dict[str, Any]:
        """
        生成答案并附带引用信息
        
        Args:
            query: 查询文本
            retrieved_docs: 检索到的文档列表
            max_length: 生成文本的最大长度
            
        Returns:
            包含答案和引用信息的字典
        """
        answer = self.generate_answer(query, retrieved_docs, max_length)
        
        # 提取引用信息
        citations = []
        for i, doc in enumerate(retrieved_docs):
            citation = {
                "id": doc.get('id', f"doc_{i}"),
                "source": doc.get('metadata', {}).get('source', 'Unknown'),
                "content": doc['content'][:200] + "..." if len(doc['content']) > 200 else doc['content']
            }
            citations.append(citation)
            
        return {
            "answer": answer,
            "citations": citations
        }