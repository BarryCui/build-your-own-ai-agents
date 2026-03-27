# 📚 Day 11: Memory Agent实战 — 用向量数据库实现RAG

---

## 🎯 今日目标

在上一节我们给Agent添加了"记忆"的概念，但那个记忆是**简单的字符串列表**——每次查询都是全量遍历，无法理解语义相似性。今天我们要实现**真正的向量记忆**，让Agent能够：

1. **理解语义**：当用户问"昨天说的那个项目"，Agent能找到关于那个项目的所有相关内容，即使没有包含"项目"这个词
2. **高效检索**：使用**向量相似度搜索**，在毫秒级别从数万条记忆中找到最相关的几条
3. **RAG流水线**：将检索到的记忆作为**上下文（Context）**注入Prompt，让LLM基于真实记忆回答

---

## 💡 理论讲解

### 🔮 什么是向量数据库？

想象你在图书馆找书。传统方式是"给每本书贴标签，然后按标签分类"——这就是关系型数据库的做法。但如果有 10000 本书，你要找"关于用AI帮助医生诊断疾病的书"，传统方式就很难办了。

**向量数据库**的做法是这样的：把每本书的内容转换成一个**数字向量**（想象成一个多维坐标），内容相似的书会落在相近的位置。当你查询时，你的查询内容也会被转换成向量，然后在向量空间中找到**距离最近**的那些书。

```
文字 → "我喜欢吃苹果" → 向量 [0.12, -0.34, 0.78, ...]
文字 → "苹果是一种水果" → 向量 [0.15, -0.30, 0.75, ...]  ← 距离近！
文字 → "Python编程指南" → 向量 [-0.89, 0.21, -0.05, ...]  ← 距离远
```

向量数据库就是专门存储和搜索这种"数字坐标"的数据库，它的搜索速度极快（用**近似最近邻**算法如HNSW），即使里面有上亿条数据也能在毫秒级返回结果。

### 🧠 RAG 是什么？

**RAG = Retrieval-Augmented Generation（检索增强生成）**

普通LLM的局限：它的知识截止到训练日期，而且无法访问你的私人数据。

RAG的解决方案：
```
用户问题 → 检索 → 相关文档 → 注入Prompt → LLM → 答案
```

举个例子：
- 用户问："我上周提到的那个Python项目进展如何？"
- 检索系统找到："用户上周说：'我正在开发一个Python爬虫项目，用的是Scrapy框架'"
- LLM收到的Prompt变成：
  ```
  已知信息：用户上周提到正在开发一个Python爬虫项目，使用Scrapy框架。
  用户问题：那个Python项目进展如何？
  回答：...
  ```

这样LLM就能准确回答，因为它"看到"了用户的私人记忆！

### 📦 ChromaDB 简介

ChromaDB 是一个专为 AI 应用设计的**轻量级向量数据库**：
- **安装简单**：一个 `pip install chromadb` 就搞定
- **API 简洁**：创建Collection、添加向量、查询，三步就上手
- **自带embedding**：可以直接用默认的文本向量化模型
- **持久化**：数据存储在本地文件，重启不丢失
- **Python原生**：纯Python实现，不需要额外服务

---

## 🔧 ChromaDB安装和使用

### 安装

```bash
pip install chromadb
```

### 快速上手

```python
import chromadb

# 创建客户端（数据会存在当前目录的 chromadb_data 文件夹）
client = chromadb.PersistentClient(path="./chromadb_data")

# 创建一个"记忆集合"
collection = client.create_collection(name="memories")

# 添加记忆（会自动生成向量）
collection.add(
    documents=["今天学习了Python基础语法"],
    ids=["memory_001"]
)

# 搜索相似的记忆
results = collection.query(
    query_texts=["Python学习进度"],
    n_results=3
)

print(results)
# {'ids': [['memory_001']], 'documents': [['今天学习了Python基础语法']], 'distances': [[0.32]]}
```

`distances` 是距离（越小越相似），我们设定了 `n_results=3` 所以最多返回3条最相似的记忆。

---

## 📊 Collection的创建和管理

### 什么是Collection？

Collection（集合）就像是数据库里的"表"。你可以创建多个Collection来分别管理不同类型的记忆：

```python
# 知识库集合
knowledge_collection = client.create_collection(name="knowledge")

# 个人记忆集合
personal_collection = client.create_collection(name="personal")

# 项目记忆集合
project_collection = client.create_collection(name="projects")
```

### Collection的高级配置

```python
# 可以指定metadata（元数据）
collection.add(
    documents=["记忆内容"],
    ids=["id_001"],
    metadatas=[{"source": "chat", "date": "2024-01-01"}]  # 附加信息
)

# 也可以指定embedding函数（如果要用特定的向量化模型）
from chromadb.utils import embedding_functions
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
collection = client.create_collection(
    name="custom_embeddings",
    embedding_function=sentence_transformer_ef
)
```

### 查看和删除Collection

```python
# 列出所有Collection
collections = client.list_collections()
print([c.name for c in collections])

# 获取指定Collection
collection = client.get_collection(name="memories")

# 删除Collection（会删除所有数据！）
client.delete_collection(name="memories")
```

---

## ➕ 添加记忆

添加记忆的完整流程：

```
文本 → 向量化模型 → 向量 + 元数据 → ChromaDB存储
```

```python
def add_memory(self, text: str, memory_id: str, metadata: dict = None):
    """
    添加一条记忆到向量数据库
    
    Args:
        text: 记忆的文本内容
        memory_id: 记忆的唯一标识符
        metadata: 可选的元数据（如来源、时间戳等）
    """
    self.collection.add(
        documents=[text],
        ids=[memory_id],
        metadatas=[metadata] if metadata else None
    )
    print(f"✅ 记忆已添加: {memory_id}")
```

### 批量添加（性能优化）

```python
def add_memories_batch(self, memories: list):
    """
    批量添加多条记忆（比单条添加快很多）
    
    memories格式: [{"id": "xxx", "text": "xxx", "metadata": {...}}, ...]
    """
    documents = [m["text"] for m in memories]
    ids = [m["id"] for m in memories]
    metadatas = [m.get("metadata") for m in memories]
    
    # ChromaDB支持批量操作，一次性添加
    self.collection.add(
        documents=documents,
        ids=ids,
        metadatas=metadatas
    )
```

> ⚡ **性能提示**：批量添加比逐条添加快 10-100 倍！因为每次添加都有IPC开销，批量操作把这个开销均摊了。

---

## 🔍 搜索记忆

搜索记忆的完整流程：

```
查询文本 → 向量化模型 → 查询向量 → ChromaDB相似度搜索 → 返回最相似的记忆
```

```python
def retrieve(self, query: str, top_k: int = 5) -> list:
    """
    从记忆库中检索与查询最相关的记忆
    
    Args:
        query: 查询文本（会自动转成向量）
        top_k: 返回最相似的top_k条记忆
    
    Returns:
        记忆列表，每条包含 id、text、distance、metadata
    """
    results = self.collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    
    # 整理返回格式
    memories = []
    for i in range(len(results["ids"][0])):
        memories.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "distance": results["distances"][0][i],
            "metadata": results["metadatas"][0][i] if results["metadatas"][0][i] else {}
        })
    
    return memories
```

### 关于距离（distance）

ChromaDB 使用 **余弦距离** 或 **欧氏距离** 来衡量向量相似性：
- **余弦距离**：衡量两个向量的方向相似性（更常用）
- 距离范围通常是 0-2，**越小越相似**
- 经验值：距离 < 0.5 表示非常相似，< 1.0 表示比较相似

---

## 🔗 RAG完整流程

```
┌─────────────────────────────────────────────────────────────┐
│                      RAG 完整流程                            │
│                                                              │
│   用户输入: "我昨天说的那个Python项目叫什么来着？"              │
│                          ↓                                   │
│              ┌───────────────────────┐                      │
│              │  1. 检索阶段 (Retrieve) │                     │
│              │  - 将问题向量化          │                     │
│              │  - 在向量库中搜索相似记忆 │                     │
│              │  - 找到: "我开始了新项目 │                     │
│              │    叫AI-News-Scraper"   │                     │
│              └───────────────────────┘                      │
│                          ↓                                   │
│              ┌───────────────────────┐                      │
│              │  2. 增强阶段 (Augment)  │                     │
│              │  - 将检索到的记忆注入     │                     │
│              │    System Prompt       │                     │
│              └───────────────────────┘                      │
│                          ↓                                   │
│              ┌───────────────────────┐                      │
│              │  3. 生成阶段 (Generate) │                     │
│              │  - LLM基于记忆回答       │                     │
│              │  - "你昨天说项目叫       │                     │
│              │    AI-News-Scraper"    │                     │
│              └───────────────────────┘                      │
│                          ↓                                   │
│                    最终回答                                  │
└─────────────────────────────────────────────────────────────┘
```

### 注入Context的代码实现

```python
def chat_with_memory(self, user_input: str) -> str:
    """
    带有记忆功能的对话
    核心：检索相关记忆 → 注入Prompt → LLM回答
    """
    # Step 1: 检索相关记忆
    relevant_memories = self.retrieve(user_input, top_k=self.top_k)
    
    # Step 2: 构建增强后的Prompt
    context_section = ""
    if relevant_memories:
        context_section = "【相关记忆】\n"
        for mem in relevant_memories:
            # 距离小于1.0的才加入（太远的不相关）
            if mem["distance"] < 1.0:
                context_section += f"- {mem['text']}\n"
    
    # Step 3: 构建完整Prompt
    system_prompt = """你是一个有帮助的AI助手，有访问用户记忆的能力。
当提供了【相关记忆】时，请基于这些记忆回答用户问题。
如果记忆中没有相关信息，请如实说明。"""
    
    full_prompt = f"{system_prompt}\n\n{context_section}\n【用户问题】\n{user_input}"
    
    # Step 4: 调用LLM
    if self.use_openai and self.openai_api_key:
        response = self._call_openai(full_prompt)
    else:
        response = self._demo_response(user_input, relevant_memories)
    
    return response
```

---

## 💻 代码实现：完整的MemoryAgent类

下面是一个功能完整的 MemoryAgent 实现，包含了所有核心功能：

### 核心架构

```
MemoryAgent
├── VectorStore (ChromaDB)
│   ├── Collection
│   └── Embedding Function
├── Memory Store (持久化元数据)
└── LLM Interface (OpenAI / Demo)
```

### 完整代码请见 `code.py`

---

## ⚡ 性能优化

### 1. 批量插入

```python
# ❌ 慢：逐条插入
for memory in memories:
    collection.add(documents=[memory["text"]], ids=[memory["id"]])

# ✅ 快：批量插入
collection.add(
    documents=[m["text"] for m in memories],
    ids=[m["id"] for m in memories]
)
```

### 2. 合理的 top_k

top_k 不是越大越好：
- **top_k 太大**：引入太多无关记忆，干扰LLM判断
- **top_k 太小**：可能遗漏重要记忆
- **推荐值**：3-5 条，对于大多数场景足够

```python
# 可以根据记忆库大小动态调整
total_memories = collection.count()
top_k = min(5, total_memories)  # 最多返回5条，最多是实际存储量
```

### 3. 缓存Embedding

如果频繁查询相同的文本，可以缓存embedding结果：

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_embedding_cached(self, text: str) -> list:
    """缓存embedding结果，避免重复计算"""
    return self.embedding_function(text)
```

### 4. 异步操作

```python
import asyncio

async def add_memory_async(self, text: str, memory_id: str):
    """异步添加记忆，不阻塞主线程"""
    await asyncio.to_thread(self.collection.add, 
                          documents=[text], ids=[memory_id])
```

### 5. 内存管理

ChromaDB 会把所有向量加载到内存中以加速搜索。如果记忆量巨大（>100万条），考虑：
- 使用支持磁盘索引的向量数据库（如Milvus、Weaviate）
- 分Collection管理（按主题、时间分段）

---

## 🐛 常见坑

### 🔴 坑1：ChromaDB版本兼容性问题

**问题描述**：
ChromaDB 更新较快，不同版本之间API可能有变化。

**症状**：
```
AttributeError: 'ChromaClient' object has no attribute 'create_collection'
```

**解决方案**：
```bash
# 指定版本安装（推荐一个稳定版本）
pip install chromadb==0.4.22

# 或者升级到最新版
pip install --upgrade chromadb
```

**预防措施**：
- 在项目中锁定依赖版本：`chromadb>=0.4.22,<0.5.0`
- 使用虚拟环境避免全局污染

### 🔴 坑2：Embedding模型选择不当

**问题描述**：
使用默认embedding模型效果不好——语义相近的内容距离反而很远。

**常见Embedding模型对比**：

| 模型 | 维度 | 速度 | 效果 | 适用场景 |
|------|------|------|------|----------|
| all-MiniLM-L6-v2 | 384 | 快 | 不错 | 通用、预算有限 |
| all-mpnet-base-v2 | 768 | 中 | 很好 | 高质量需求 |
| text-embedding-ada-002 | 1536 | 中 | 很好 | OpenAI官方 |
| bge-large-zh | 1024 | 慢 | 很好（中文） | 中文场景 |

**中文场景推荐**：
```python
# 使用中文优化的embedding模型
from chromadb.utils import embedding_functions
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="shibing624/text2vec-base-chinese"
)
```

### 🔴 坑3：内存占用过高

**问题描述**：
ChromaDB 将向量全部加载到内存，几十GB的数据可能撑爆内存。

**症状**：
```
Killed (进程被系统OOM Killer杀死)
```

**解决方案**：
```python
# 方案1：使用PersistentClient而不是DirectClient
client = chromadb.PersistentClient(path="/path/to/storage")

# 方案2：限制客户端数量（多进程场景）
client = chromadb.HttpClient(host="localhost", port=8000)

# 方案3：清理不需要的Collection
client.delete_collection(name="temp_memories")
```

### 🔴 坑4：检索结果为空的处理

**问题描述**：
查询返回空结果，不知道是记忆库为空还是查询有问题。

**代码改进**：
```python
def retrieve(self, query: str, top_k: int = 5):
    results = self.collection.query(
        query_texts=[query],
        n_results=top_k
    )
    
    # 检查是否真的没有结果
    if not results["ids"] or not results["ids"][0]:
        return []  # 记忆库是空的
    
    # 检查距离，如果最相似的距离都很远（>2.0），说明确实不匹配
    if results["distances"][0][0] > 2.0:
        return []  # 确实没有相似的记忆
```

### 🔴 坑5：ID重复导致添加失败

**问题描述**：
添加记忆时提示 ID 已存在。

**解决方案**：
```python
# 使用唯一ID生成策略
import uuid
memory_id = f"memory_{uuid.uuid4().hex[:8]}_{int(time.time())}"
```

### 🔴 坑6：向量维度不匹配

**问题描述**：
切换embedding模型后，向量维度变了，无法搜索。

**原因**：
每个embedding模型输出的向量维度不同：
- MiniLM-L6: 384维
- MPNet: 768维
- ADA-002: 1536维

**解决**：
切换embedding模型后，需要**重建Collection**，老数据无法直接复用。

### 🔴 坑7：Embedding模型首次加载超时报错

**问题描述**：
`sentence-transformers` 首次加载模型时需要下载权重，耗时较长，新手误以为是卡死或失败。

**症状**：
```
TimeoutError: Connection pool is full
```
或者程序hang住5分钟后才继续。

**解决方案**：
```python
from sentence_transformers import SentenceTransformer
import warnings
warnings.filterwarnings("ignore")

# 首次加载前先预热
print("正在加载Embedding模型（首次约需2-5分钟）...")
model = SentenceTransformer("shibing624/text2vec-base-chinese")
print("模型加载完成！")
```

**预防措施**：
- 首次运行时确保网络畅通
- 可以预先下载模型到本地：`model.save("/local/path")`
- 设置合理的timeout，不要误判为失败

### 🔴 坑8：Collection不存在就添加数据

**问题描述**：
忘记先创建Collection，直接调用`add()`报错：`IndexError: Collection ... does not exist`。

**解决方案**：
```python
# 先检查collection是否存在，不存在则创建
def get_or_create_collection(client, name, embedding_fn):
    try:
        return client.get_collection(name=name, embedding_function=embedding_fn)
    except Exception:
        print(f"Collection '{name}' 不存在，正在创建...")
        return client.create_collection(name=name, embedding_function=embedding_fn)

collection = get_or_create_collection(client, "memory", embedding_fn)
collection.add(...)  # 现在可以安全添加了
```

### 🔴 坑9：ChromaDB持久化路径权限问题

**问题描述**：
使用`PersistentClient`时，指定路径没有写入权限，进程崩溃。

**症状**：
```
PermissionError: [Errno 13] Permission denied: '/root/.chroma/...'
```

**解决方案**：
```python
# 确保路径存在且可写
import os
db_path = "./chroma_data"
os.makedirs(db_path, exist_ok=True)

client = chromadb.PersistentClient(path=db_path)
```

---

## ✅ 验收标准

完成今天的学习后，你能够：

- [ ] **安装并运行ChromaDB**，成功创建第一个Collection
- [ ] **实现add_memory方法**，能够向向量数据库添加记忆
- [ ] **实现retrieve方法**，能够根据语义相似度检索记忆
- [ ] **实现chat_with_memory方法**，完成完整的RAG流程
- [ ] **理解向量相似度原理**，知道距离越小越相似的含义
- [ ] **解决至少2个常见坑**（版本问题、ID重复等）
- [ ] **能够解释为什么向量检索比关键词匹配更强大**
- [ ] **用Demo模式完整运行一次MemoryAgent**，不需要API Key
- [ ] **能用ChromaDB存储和检索中文文本**，支持中文Embedding
- [ ] **能实现基于相似度的记忆过滤**，过滤掉低相似度记忆
- [ ] **RAG流程能够返回相关上下文**，而非无关噪声

完成今天的学习后，你能够：

- [ ] **安装并运行ChromaDB**，成功创建第一个Collection
- [ ] **实现add_memory方法**，能够向向量数据库添加记忆
- [ ] **实现retrieve方法**，能够根据语义相似度检索记忆
- [ ] **实现chat_with_memory方法**，完成完整的RAG流程
- [ ] **理解向量相似度原理**，知道距离越小越相似的含义
- [ ] **解决至少2个常见坑**（版本问题、ID重复等）
- [ ] **能够解释为什么向量检索比关键词匹配更强大**
- [ ] **用Demo模式完整运行一次MemoryAgent**，不需要API Key

---

## 📚 拓展阅读

### 官方资源
- [ChromaDB官方文档](https://docs.trychroma.com/) - 官方教程和API文档
- [ChromaDB GitHub](https://github.com/chroma-core/chroma) - 源码和Issues

### 向量数据库对比
- **Milvus**：国产开源，分布式支持，适合大规模数据
- **Weaviate**：自带GraphQL接口，语义搜索很强
- **Pinecone**：云服务，无需运维，托管向量数据库
- **Qdrant**：Rust实现，性能极高，支持过滤搜索

### Embedding模型
- [HuggingFace Embedding模型列表](https://huggingface.co/models?library=sentence-transformers)
- [MTEB排行榜](https://huggingface.co/spaces/mteb/leaderboard) - Embedding模型评测榜单

### RAG进阶
- **Query Expansion**：将一个查询扩展成多个相关查询，提升召回率
- **Reranking**：先用向量检索召回100条，再用更精准的模型排序取Top 5
- **Hybrid Search**：结合关键词匹配（BM25）和向量搜索

### 实践项目
- [LangChain Chroma集成](https://python.langchain.com/docs/integrations/vectorstores/chroma) - LangChain框架的Chroma支持
- [LlamaIndex Chroma教程](https://gpt-index.readthedocs.io/en/latest/examples/vector_stores/ChromaIndexDemo.html)

---

## 📝 今日作业

1. **基础题**：使用ChromaDB创建一个记忆库，添加5条不同主题的记忆，然后用3个不同角度的查询测试检索效果

2. **进阶题**：实现一个"私人知识助手"，能够：
   - 读取本地txt/md文件作为知识
   - 用户提问时先检索相关知识
   - 用LLM基于检索结果回答

3. **挑战题**：分析不同embedding模型在同一批数据上的检索质量差异，撰写分析报告

---

**下一节预告**：我们将学习如何让Agent"上网冲浪"——用Browser Agent访问网页、提取信息，构建真正能获取实时信息的AI助手！
