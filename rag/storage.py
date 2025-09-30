import chromadb
from chromadb.config import Settings
import numpy as np
from typing import List, Dict, Any, Union
import os
import uuid
import time
from threading import Lock, Timer


class VectorStore:
    """
    向量存储器，用于存储和检索文档嵌入向量
    """

    def __init__(self, persist_directory: str = "./indexes"):
        """
        初始化向量存储
        
        Args:
            persist_directory: 持久化存储目录
        """
        self.persist_directory = persist_directory
        
        # 确保存储目录存在
        os.makedirs(persist_directory, exist_ok=True)
        
        # 初始化ChromaDB客户端
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # 动态批处理相关属性
        self.batch_queue = []
        self.batch_lock = Lock()
        self.batch_timer = None
        self.batch_timeout = 0.1  # 100ms批处理超时
        self.batch_size = 10

    def create_collection(self, collection_name: str):
        """
        创建集合
        
        Args:
            collection_name: 集合名称
        """
        self.collection = self.client.create_collection(name=collection_name)
        
    def get_or_create_collection(self, collection_name: str):
        """
        获取或创建集合
        
        Args:
            collection_name: 集合名称
        """
        self.collection = self.client.get_or_create_collection(name=collection_name)
        
    def add_documents(self, 
                     embeddings: List[List[float]], 
                     documents: List[str], 
                     metadatas: List[Dict[str, Any]] = None,
                     ids: List[str] = None):
        """
        添加文档到向量存储
        
        Args:
            embeddings: 文档嵌入向量列表
            documents: 文档内容列表
            metadatas: 文档元数据列表
            ids: 文档ID列表
        """
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in range(len(documents))]
            
        self.collection.add(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
    def search(self, query_embedding: List[float], n_results: int = 5) -> Dict[str, Any]:
        """
        根据查询向量搜索相似文档
        
        Args:
            query_embedding: 查询向量
            n_results: 返回结果数量
            
        Returns:
            搜索结果
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        return results
        
    def search_batch(self, query_embeddings: List[List[float]], n_results: int = 5) -> List[Dict[str, Any]]:
        """
        批量搜索相似文档（动态批处理）
        
        Args:
            query_embeddings: 查询向量列表
            n_results: 每个查询返回结果数量
            
        Returns:
            搜索结果列表
        """
        all_results = []
        for query_embedding in query_embeddings:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            all_results.append(results)
            
        return all_results
        
    def delete_collection(self, collection_name: str):
        """
        删除集合
        
        Args:
            collection_name: 集合名称
        """
        self.client.delete_collection(name=collection_name)
        
    def list_collections(self):
        """
        列出所有集合
        
        Returns:
            集合列表
        """
        return self.client.list_collections()