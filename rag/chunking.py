import re
from typing import List, Dict, Any


class DocumentChunker:
    """
    文档分块器，用于将技术文档分割成小块
    """

    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """
        初始化分块器
        
        Args:
            chunk_size: 每块的最大字符数
            overlap: 块之间的重叠字符数
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        将文本分割成块
        
        Args:
            text: 要分割的文本
            metadata: 文档元数据
            
        Returns:
            分割后的文档块列表
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = min(start + self.chunk_size, text_length)
            chunk = text[start:end]
            
            chunks.append({
                "content": chunk,
                "metadata": metadata or {},
                "start": start,
                "end": end
            })
            
            # 如果这是最后一块，则退出循环
            if end == text_length:
                break
                
            # 移动开始位置，考虑重叠
            start = end - self.overlap
            
        return chunks

    def chunk_markdown(self, markdown_text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        针对Markdown文档的分块方法，尽量保持标题结构的完整性
        
        Args:
            markdown_text: Markdown格式的文本
            metadata: 文档元数据
            
        Returns:
            分割后的文档块列表
        """
        # 按标题分割文档
        sections = re.split(r'(^##*\s.+?$)', markdown_text, flags=re.MULTILINE)
        
        # 移除空字符串
        sections = [s for s in sections if s.strip()]
        
        chunks = []
        current_chunk = ""
        current_metadata = metadata or {}
        
        for section in sections:
            # 如果是标题
            if re.match(r'^##*\s.+?$', section.strip()):
                # 如果当前块太长，先保存
                if len(current_chunk) + len(section) > self.chunk_size and current_chunk:
                    chunks.append({
                        "content": current_chunk,
                        "metadata": current_metadata.copy(),
                        "start": 0,
                        "end": len(current_chunk)
                    })
                    current_chunk = ""
                
                current_chunk += section + "\n"
            else:
                # 处理内容部分
                lines = section.split('\n')
                for line in lines:
                    if len(current_chunk) + len(line) > self.chunk_size:
                        # 保存当前块
                        chunks.append({
                            "content": current_chunk,
                            "metadata": current_metadata.copy(),
                            "start": 0,
                            "end": len(current_chunk)
                        })
                        
                        # 保留部分内容作为重叠
                        overlap_content = ""
                        if self.overlap > 0:
                            # 获取最后几行作为重叠
                            chunk_lines = current_chunk.split('\n')
                            overlap_chars = 0
                            for l in reversed(chunk_lines):
                                if overlap_chars + len(l) <= self.overlap:
                                    overlap_content = l + "\n" + overlap_content
                                    overlap_chars += len(l) + 1
                                else:
                                    break
                        
                        current_chunk = overlap_content + line + "\n"
                    else:
                        current_chunk += line + "\n"
        
        # 添加最后一个块
        if current_chunk:
            chunks.append({
                "content": current_chunk,
                "metadata": current_metadata.copy(),
                "start": 0,
                "end": len(current_chunk)
            })
            
        return chunks

    def chunk_code_document(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        针对包含代码的技术文档进行分块
        
        Args:
            text: 包含代码的技术文档
            metadata: 文档元数据
            
        Returns:
            分割后的文档块列表
        """
        # 这里可以实现更复杂的代码感知分块逻辑
        # 目前使用基础的文本分块
        return self.chunk_text(text, metadata)