from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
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


class TextEmbedder:
    """
    文本嵌入器，用于将文本转换为向量表示
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        初始化嵌入器
        
        Args:
            model_name: 使用的预训练模型名称
        """
        self.model_name = model_name
        
        # 尝试多次加载模型，以应对网络不稳定的情况
        max_retries = 3
        for attempt in range(max_retries):
            try:
                self.model = SentenceTransformer(model_name)
                break
            except Exception as e:
                print(f"第 {attempt + 1} 次尝试加载模型失败: {e}")
                if attempt < max_retries - 1:
                    print("等待5秒后重试...")
                    time.sleep(5)
                else:
                    raise e

    def embed_text(self, text: str) -> np.ndarray:
        """
        将单个文本转换为向量
        
        Args:
            text: 输入文本
            
        Returns:
            文本的向量表示（已归一化）
        """
        embedding = self.model.encode(text)
        # 向量归一化
        normalized_embedding = self._normalize_vector(embedding)
        return normalized_embedding

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        将多个文本转换为向量
        
        Args:
            texts: 输入文本列表
            
        Returns:
            文本的向量表示数组（已归一化）
        """
        embeddings = self.model.encode(texts)
        # 向量归一化
        normalized_embeddings = self._normalize_vectors(embeddings)
        return normalized_embeddings

    def _normalize_vector(self, vector: np.ndarray) -> np.ndarray:
        """
        对单个向量进行L2归一化
        
        Args:
            vector: 输入向量
            
        Returns:
            归一化后的向量
        """
        norm = np.linalg.norm(vector)
        if norm == 0:
            return vector
        return vector / norm

    def _normalize_vectors(self, vectors: np.ndarray) -> np.ndarray:
        """
        对多个向量进行L2归一化
        
        Args:
            vectors: 输入向量数组
            
        Returns:
            归一化后的向量数组
        """
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1  # 避免除零错误
        return vectors / norms

    def get_embedding_dimension(self) -> int:
        """
        获取嵌入向量的维度
        
        Returns:
            向量维度
        """
        # 通过编码一个示例文本获取维度
        sample_embedding = self.embed_text("Sample text")
        return len(sample_embedding)