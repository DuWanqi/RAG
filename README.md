# RAG Project

这是一个基于Retrieval-Augmented Generation (RAG)技术的项目，主要用于处理技术文档的检索和问答。

## 功能特性

- 数据分块 (Chunking)
- 向量嵌入 (Embedding)
- 存储索引 (Storage & Indexing)
- 检索 (Retrieval)
- 重排序 (Rerank)
- 增强与生成 (Augmentation & Generation)

## 项目结构

```
RAG/
├── data/                 # 存放原始文档数据
├── documents/            # 处理后的文档
├── embeddings/           # 嵌入模型
├── indexes/              # 索引存储
├── rag/
│   ├── chunking.py       # 数据分块模块
│   ├── embedding.py      # 向量嵌入模块
│   ├── storage.py        # 存储索引模块
│   ├── retrieval.py      # 检索模块
│   ├── rerank.py         # 重排序模块
│   └── generation.py     # 增强与生成模块
├── main.py               # 主程序入口
├── requirements.txt      # 项目依赖
└── README.md
```

## 使用的模型

本项目使用的所有模型均为免费、开源的模型：

1. **嵌入模型**: `all-MiniLM-L6-v2`
   - 大小：约80MB
   - 参数量：约2200万
   - 用途：将文本转换为向量表示
   - 来源：Sentence Transformers

2. **重排序模型**: `cross-encoder/ms-marco-MiniLM-L-6-v2`
   - 大小：约90MB
   - 参数量：约2200万
   - 用途：对检索结果进行相关性重排序
   - 来源：Microsoft / Hugging Face

3. **生成模型**: OpenRouter API
   - 用途：根据检索到的文档生成自然语言答案
   - 来源：OpenRouter提供的免费模型

所有嵌入和重排序模型都会在首次运行时自动下载到本地，生成模型通过OpenRouter API在线调用。

## 模型下载说明

嵌入和重排序模型会在你第一次运行构建知识库命令时自动下载：

### 下载触发命令
```bash
# 方法1：直接构建知识库
python main.py --build

# 方法2：交互模式下构建知识库
python main.py
# 然后在交互模式下输入
build
```

### 下载位置
- **默认位置**：
  - Windows: `C:\Users\{用户名}\.cache\huggingface\transformers\`
  - Linux/Mac: `~/.cache/huggingface/transformers/`
- **自定义位置**：
  - 可以在 `.env` 文件中设置 `MODEL_CACHE_DIR` 变量指定下载路径
  - 例如：`MODEL_CACHE_DIR=D:/models/cache`

### 下载时间
- 快速网络（>50Mbps）：总共约30秒
- 中等网络（10-50Mbps）：总共约1-2分钟
- 慢速网络（<10Mbps）：总共约5-10分钟

### 网络要求
在中国大陆地区，由于网络限制，可能需要：
1. 科学上网工具（推荐）
2. 或配置国内镜像源：

在 `.env` 文件中取消注释并配置以下行：
```
HF_ENDPOINT=https://hf-mirror.com
```

建议在运行 `python main.py --build` 命令前开启科学上网工具，以确保模型能够顺利下载。

### 手动下载模型（推荐网络不稳定的用户）

如果自动下载经常失败，你可以手动下载模型：

1. 访问 https://hf-mirror.com/sentence-transformers/all-MiniLM-L6-v2 下载嵌入模型
2. 访问 https://hf-mirror.com/cross-encoder/ms-marco-MiniLM-L-6-v2 下载重排序模型
3. 将模型文件解压到缓存目录中

## OpenRouter模型选择

OpenRouter提供了多种免费模型，你可以根据需要在 `.env` 文件中配置：

- `mistralai/mistral-7b-instruct:free` - 通用型，质量较好，推荐默认使用
- `deepseek-chat` - 代码理解能力强，适合技术文档包含大量代码的情况
- `qwen/qwen2-7b-instruct:free` - 阿里Qwen系列，中文支持好，适合中文文档

## OpenRouter API配置

1. 访问 [OpenRouter](https://openrouter.ai/) 注册账号并获取API密钥
2. 复制 `.env.example` 文件为 `.env`:
   ```bash
   cp .env.example .env
   ```
3. 在 `.env` 文件中填入你的OpenRouter API密钥:
   ```
   OPENROUTER_API_KEY=your_actual_api_key_here
   ```

## 环境配置

建议创建一个独立的Python虚拟环境来运行此项目：

1. 克隆或下载项目到本地
2. 打开命令行工具，进入项目根目录：
   ```bash
   cd d:\projects\RAG
   ```

3. 创建虚拟环境：
   ```bash
   python -m venv venv
   ```

4. 激活虚拟环境：
   - Windows系统：
     ```bash
   venv\Scripts\activate
     ```
   - Linux/Mac系统：
     ```bash
   source venv/bin/activate
     ```

5. 安装项目依赖：
   ```bash
   pip install -r requirements.txt
   ```

## 使用方法

### 构建知识库
```bash
python main.py --build
```

### 查询知识库
```bash
python main.py --query "你的问题"
```

### 交互模式
```bash
python main.py
```

在交互模式下，你可以输入以下命令：
- `build` - 构建知识库
- `query 你的问题` - 查询知识库
- `quit` - 退出程序