import os
import argparse
import textwrap
from functools import wraps
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rag.chunking import DocumentChunker
from rag.embedding import TextEmbedder
from rag.storage import VectorStore
from rag.retrieval import DocumentRetriever
from rag.rerank import ReRanker
from rag.generation import AnswerGenerator
from typing import List, Dict, Any

console = Console()
progress_columns = [
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
]


def handle_errors(default_return=None):
    """统一的错误处理装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                console.print(f"[red]错误：{str(e)}[/red]")
                return default_return
        return wrapper
    return decorator

@handle_errors([])
def load_documents(data_dir: str = "./data") -> List[Dict[str, Any]]:
    """
    从指定目录加载文档
    
    Args:
        data_dir: 文档目录路径
        
    Returns:
        文档列表
    """
    documents = []
    
    if not os.path.exists(data_dir):
        console.print(f"[yellow]警告：目录 [bold]{data_dir}[/bold] 不存在[/yellow]")
        return documents
        
    with Progress(*progress_columns, console=console) as progress:
        task = progress.add_task("[cyan]正在加载文档...", total=len(os.listdir(data_dir)))
        
        for filename in os.listdir(data_dir):
            file_path = os.path.join(data_dir, filename)
            
            # 只处理文本文件
            if filename.endswith(('.txt', '.md', '.markdown')):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        documents.append({
                            "content": content,
                            "metadata": {
                                "source": filename,
                                "path": file_path
                            }
                        })
                        console.print(f"[green]✓ 已加载文档: {filename}[/green]")
                except Exception as e:
                    console.print(f"[red]✗ 加载文档 {filename} 时出错: {e}[/red]")
            progress.update(task, advance=1)
                
    return documents


@handle_errors()
def build_knowledge_base(documents: List[Dict[str, Any]]):
    """
    构建知识库
    
    Args:
        documents: 文档列表
    """
    console.print("\n[blue]====================[/blue]")
    console.print("[blue]开始构建知识库...[/blue]")
    console.print("[blue]====================[/blue]")
    
    # 初始化组件
    chunker = DocumentChunker(chunk_size=1000, overlap=200)
    embedder = TextEmbedder()
    vector_store = VectorStore("./indexes")
    vector_store.get_or_create_collection("tech_docs")
    
    # 分块处理文档
    all_chunks = []
    with Progress(*progress_columns, console=console) as progress:
        task = progress.add_task("[cyan]正在分块文档...", total=len(documents))
        
        for doc in documents:
            # 根据文件类型选择分块方法
            if doc['metadata']['source'].endswith(('.md', '.markdown')):
                chunks = chunker.chunk_markdown(doc['content'], doc['metadata'])
            else:
                chunks = chunker.chunk_text(doc['content'], doc['metadata'])
                
            all_chunks.extend(chunks)
            progress.update(task, advance=1)
            console.print(f"[green]✓ 文档 {doc['metadata']['source']} 被分割为 {len(chunks)} 块[/green]")
    
    console.print(f"[cyan]✓ 总共生成 {len(all_chunks)} 个文档块[/cyan]")
    
    # 提取文本内容和元数据
    texts = [chunk['content'] for chunk in all_chunks]
    metadatas = [chunk['metadata'] for chunk in all_chunks]
    
    # 生成嵌入向量
    with Progress(*progress_columns, console=console) as progress:
        task = progress.add_task("[cyan]正在生成嵌入向量...", total=1)
        embeddings = embedder.embed_texts(texts)
        progress.update(task, advance=1)
    
    console.print(f"[cyan]✓ 嵌入向量维度: {len(embeddings[0])}[/cyan]")
    
    # 存储到向量数据库
    with Progress(*progress_columns, console=console) as progress:
        task = progress.add_task("[cyan]正在存储到向量数据库...", total=1)
        vector_store.add_documents(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas
        )
        progress.update(task, advance=1)
    
    console.print("\n[green]====================[/green]")
    console.print("[green]✓ 知识库构建完成![/green]")
    console.print("[green]====================[/green]")


def query_knowledge_base(query: str):
    """
    查询知识库
    
    Args:
        query: 查询问题
    """
    print(f"正在查询: {query}")
    
    # 初始化组件
    embedder = TextEmbedder()
    vector_store = VectorStore("./indexes")
    vector_store.get_or_create_collection("tech_docs")
    retriever = DocumentRetriever(vector_store, embedder)
    reranker = ReRanker()
    
    try:
        generator = AnswerGenerator()
    except ValueError as e:
        print(f"错误: {e}")
        print("请确保已在.env文件中正确配置OpenRouter API密钥")
        return
    
    # 检索相关文档
    print("正在检索相关文档...")
    retrieved_docs = retriever.retrieve(query, top_k=10)
    print(f"检索到 {len(retrieved_docs)} 个相关文档")
    
    # 重排序
    print("正在重排序...")
    reranked_docs = reranker.rerank(query, retrieved_docs, top_k=5)
    print(f"重排序后选择前 {len(reranked_docs)} 个文档")
    
    # 生成答案
    print("正在生成答案...")
    result = generator.generate_answer_with_citation(query, reranked_docs)
    
    print("\n答案:")
    print(result['answer'])
    
    print("\n引用:")
    for i, citation in enumerate(result['citations'], 1):
        print(f"{i}. {citation['source']}")
        print(f"   {citation['content'][:100]}...")
        print()


def main():
    """
    主函数
    """
    console.print("[bold blue]欢迎使用RAG系统[/bold blue]")
    
    parser = argparse.ArgumentParser(description="RAG系统")
    parser.add_argument("--build", action="store_true", help="构建知识库")
    parser.add_argument("--query", type=str, help="查询问题")
    
    args = parser.parse_args()
    
    if args.build:
        # 构建知识库
        console.print("[blue]正在加载文档...[/blue]")
        documents = load_documents("./data")
        if documents:
            build_knowledge_base(documents)
            console.print("[green]✓ 知识库构建完成[/green]")
        else:
            console.print("[yellow]警告：没有找到文档，请将文档放入 ./data 目录[/yellow]")
    elif args.query:
        # 查询知识库
        query_knowledge_base(args.query)
    else:
        # 交互式模式
        console.print("[blue]进入交互模式[/blue]")
        console.print("输入 'build' 构建知识库")
        console.print("输入 'query <问题>' 查询知识库")
        console.print("输入 'quit' 退出")
        
        while True:
            try:
                user_input = input("\n> ").strip()
                
                if user_input.lower() == 'quit':
                    break
                elif user_input.lower() == 'build':
                    console.print("[blue]正在加载文档...[/blue]")
                    documents = load_documents("./data")
                    if documents:
                        build_knowledge_base(documents)
                        console.print("[green]✓ 知识库构建完成[/green]")
                    else:
                        console.print("[yellow]警告：没有找到文档，请将文档放入 ./data 目录[/yellow]")
                elif user_input.startswith('query '):
                    query = user_input[6:]  # 移除 'query ' 前缀
                    query_knowledge_base(query)
                else:
                    console.print("[yellow]未知命令，请重新输入[/yellow]")
            except KeyboardInterrupt:
                console.print("\n[yellow]检测到Ctrl+C，正在退出...[/yellow]")
                break
            except Exception as e:
                console.print(f"[red]发生错误: {str(e)}[/red]")
                console.print("[blue]输入 'quit' 退出或继续使用系统[/blue]")

    console.print("[bold blue]感谢使用RAG系统[/bold blue]")


if __name__ == "__main__":
    main()