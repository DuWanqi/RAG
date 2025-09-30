from typing import List, Dict, Any
import numpy as np
from sentence_transformers import CrossEncoder
import os
import time
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 设置模型缓存目录
model_cache_dir = os.getenv("MODEL_CACHE_DIR")
if model_cache_dir:
    os.environ['SENTENCE_TRANSFORMERS_HOME'] = model_cache_dir
    os.environ['HF_HOME'] = os.path.join(model_cache_dir, 'huggingface')

# 设置HuggingFace镜像源
hf_endpoint = os.getenv("HF_ENDPOINT")
if hf_endpoint:
    os.environ['HF_ENDPOINT'] = hf_endpoint


class ReRanker:
    """
    重排序器，用于对检索结果进行重新排序
    """

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        初始化重排序器
        
        Args:
            model_name: 用于重排序的交叉编码器模型名称
        """
        # 尝试多次加载模型，以应对网络不稳定的情况
        max_retries = 3
        for attempt in range(max_retries):
            try:
                self.model = CrossEncoder(model_name)
                break
            except Exception as e:
                print(f"第 {attempt + 1} 次尝试加载模型失败: {e}")
                if attempt < max_retries - 1:
                    print("等待5秒后重试...")
                    time.sleep(5)
                else:
                    raise e

    def rerank(self, query: str, documents: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        对检索到的文档进行重排序
        
        Args:
            query: 查询文本
            documents: 检索到的文档列表
            top_k: 返回的文档数量
            
        Returns:
            重排序后的文档列表
        """
        if not documents:
            return []
            
        # 准备输入数据
        sentence_pairs = [[query, doc['content']] for doc in documents]
        
        # 计算相关性分数
        scores = self.model.predict(sentence_pairs)
        
        # 将分数添加到文档中
        for i, doc in enumerate(documents):
            doc['rerank_score'] = float(scores[i])
            
        # 根据分数排序
        reranked_docs = sorted(documents, key=lambda x: x['rerank_score'], reverse=True)
        
        # 返回前top_k个结果
        return reranked_docs[:top_k]

    def rerank_batch(self, queries: List[str], documents_list: List[List[Dict[str, Any]]], top_k: int = 5) -> List[List[Dict[str, Any]]]:
        """
        批量重排序
        
        Args:
            queries: 查询文本列表
            documents_list: 每个查询对应的文档列表
            top_k: 每个查询返回的文档数量
            
        Returns:
            每个查询重排序后的文档列表
        """
        batch_results = []
        for query, documents in zip(queries, documents_list):
            reranked_docs = self.rerank(query, documents, top_k)
            batch_results.append(reranked_docs)
            
        return batch_results