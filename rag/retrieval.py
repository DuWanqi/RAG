from typing import List, Dict, Any
from .embedding import TextEmbedder
from .storage import VectorStore
import time
from threading import Lock


class DocumentRetriever:
    """
    文档检索器，用于根据查询检索相关文档
    """

    def __init__(self, vector_store: VectorStore, embedder: TextEmbedder):
        """
        初始化检索器
        
        Args:
            vector_store: 向量存储实例
            embedder: 文本嵌入器实例
        """
        self.vector_store = vector_store
        self.embedder = embedder

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        根据查询检索相关文档
        
        Args:
            query: 查询文本
            top_k: 返回的文档数量
            
        Returns:
            检索到的文档列表
        """
        # 将查询转换为向量
        query_embedding = self.embedder.embed_text(query).tolist()
        
        # 搜索相似文档
        results = self.vector_store.search(query_embedding, top_k)
        
        # 整理结果
        retrieved_docs = []
        for i in range(len(results['ids'][0])):
            doc = {
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else None
            }
            retrieved_docs.append(doc)
            
        return retrieved_docs

    def retrieve_batch(self, queries: List[str], top_k: int = 5) -> List[List[Dict[str, Any]]]:
        """
        批量检索文档（动态批处理）
        
        Args:
            queries: 查询文本列表
            top_k: 每个查询返回的文档数量
            
        Returns:
            每个查询的检索结果列表
        """
        # 将查询转换为向量
        query_embeddings = [self.embedder.embed_text(query).tolist() for query in queries]
        
        # 批量搜索相似文档
        results_list = self.vector_store.search_batch(query_embeddings, top_k)
        
        # 整理结果
        batch_retrieved_docs = []
        for results in results_list:
            retrieved_docs = []
            for i in range(len(results['ids'][0])):
                doc = {
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                }
                retrieved_docs.append(doc)
            batch_retrieved_docs.append(retrieved_docs)
            
        return batch_retrieved_docs