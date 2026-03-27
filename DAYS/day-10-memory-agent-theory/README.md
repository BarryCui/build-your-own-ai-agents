# Day 10: Memory Agent 理论

**难度:** ⭐⭐⭐⭐  
**状态:** ✅ 完成  
**时间:** ~2.5小时  
**周:** 第2周 · 第1部分

---

## 🎯 今日目标

通过本节学习，你将掌握：
1. 理解为什么 AI Agent 需要 Memory 系统
2. 掌握短时记忆（Short-term Memory）与长时记忆（Long-term Memory）的区别
3. 理解记忆的编码、存储、检索机制
4. 掌握基于向量检索的 RAG（Retrieval-Augmented Generation）架构
5. 学会设计多层次记忆系统

---

## 📚 理论

### 理论一：为什么 AI Agent 需要记忆系统

> **💡 KEY INSIGHT**
> 没有记忆的 AI Agent 就像每次都从零开始的实习生——它无法记住你的偏好、之前的对话历史、或已经完成的任务。记忆系统是让 Agent 变得"真正有用"的关键。

#### AI Agent 的记忆问题

**问题1：上下文窗口的限制**
```
GPT-4o: 128K tokens 上下文窗口
GPT-3.5: 16K tokens 上下文窗口
```

即使有 128K tokens 的上下文窗口，也无法容纳无限的历史信息。更重要的是，当上下文变得过长时：
- LLM 的注意力会分散
- 检索相关信息变得更困难
- API 成本显著增加

**问题2：跨会话记忆的缺失**
```
会话 1（昨天）: 用户提到喜欢喝美式咖啡，不加糖
会话 2（今天）: 用户问"我上次说想喝什么来着？" → Agent 忘记了
```

**问题3：知识的遗忘与更新**
LLM 的知识有截止日期，而且无法自动学习新信息。当用户说"我的项目上周刚上线"时，Agent 无法知道具体是哪天、什么项目。

#### 记忆系统的价值

| 无记忆 Agent | 有记忆 Agent |
|--------------|--------------|
| 每次对话都是新开始 | 记住用户偏好和历史 |
| 无法利用历史信息 | 主动关联历史上下文 |
| 回复缺乏个性化 | 提供个性化服务 |
| 效率低下 | 越用越聪明 |

---

### 理论二：短时记忆 vs 长时记忆

> **💡 KEY INSIGHT**
> 就像人类的记忆分为短时记忆和长时记忆一样，AI Agent 也需要双层记忆架构：短时记忆处理当前会话，长时记忆存储跨会话的持久信息。

#### 短时记忆（Short-term Memory）

**定义**：当前会话期间的信息，通常存储在内存中，会话结束后清除。

**特点**：
- 存储位置：内存（RAM）
- 生命周期：当前会话
- 容量：受上下文窗口限制
- 访问速度：极快（O(1)）

**内容**：
```
短时记忆内容示例：
- 当前对话的完整历史
- 用户当前问题的上下文
- Agent 当前的推理状态
- 本次会话中定义的临时变量
```

**实现方式**：
```python
class ShortTermMemory:
    """短时记忆 - 使用简单的列表存储"""
    
    def __init__(self, max_messages: int = 100):
        self.messages: List[dict] = []
        self.max_messages = max_messages
    
    def add(self, role: str, content: str) -> None:
        """添加消息"""
        self.messages.append({"role": role, "content": content})
        # 超出容量时移除最早的（但保留系统 prompt）
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)
    
    def get_recent(self, n: int = 10) -> List[dict]:
        """获取最近 n 条消息"""
        return self.messages[-n:]
    
    def clear(self) -> None:
        """清空短时记忆"""
        self.messages.clear()
```

#### 长时记忆（Long-term Memory）

**定义**：跨会话持久存储的信息，即使 Agent 重启也不会丢失。

**特点**：
- 存储位置：数据库、向量存储、文件系统
- 生命周期：持久
- 容量：几乎无限（取决于存储系统）
- 访问速度：相对较慢（需要检索）

**内容**：
```
长时记忆内容示例：
- 用户偏好（喜欢美式咖啡、不喜欢辣）
- 历史任务（上周完成了 XX 项目）
- 领域知识（公司的产品线、团队成员）
- 经验总结（之前这样做效果最好）
```

**实现方式**：
```python
class LongTermMemory:
    """长时记忆 - 使用向量数据库"""
    
    def __init__(self, vector_store):
        self.vector_store = vector_store
        self.entity_store = {}  # 结构化数据
    
    async def add(self, content: str, metadata: dict = None) -> str:
        """添加记忆"""
        embedding = await get_embedding(content)
        memory_id = generate_id()
        
        self.vector_store.add(
            id=memory_id,
            vector=embedding,
            text=content,
            metadata=metadata or {}
        )
        return memory_id
    
    async def search(self, query: str, top_k: int = 5) -> List[dict]:
        """检索相关记忆"""
        query_embedding = await get_embedding(query)
        results = self.vector_store.search(
            vector=query_embedding,
            top_k=top_k
        )
        return results
```

---

### 理论三：记忆的编码与向量化

> **💡 KEY INSIGHT**
> 记忆的核心挑战是"如何快速找到相关内容"。向量检索（Vector Search）是目前最有效的解决方案——它通过将文本转换为数学向量，让计算机能高效地计算"语义相似度"。

#### 文本向量化的原理

```
文本: "我喜欢在星巴克喝美式咖啡"
        ↓
    [0.123, -0.456, 0.789, ..., 0.234]  (1536维向量)
        ↓
    存储到向量数据库
```

**为什么用向量？**
- 文本比较："咖啡" vs "咖啡馆" → 字符串不同，但语义相似
- 向量比较：cosine_similarity(vec("咖啡"), vec("咖啡馆")) → 0.92 → 语义相近！

#### 常用 Embedding 模型

| 模型 | 维度 | 特点 | 提供商 |
|------|------|------|--------|
| text-embedding-3-large | 3072 | 最佳质量 | OpenAI |
| text-embedding-3-small | 1536 | 高性价比 | OpenAI |
| text-embedding-ada-002 | 1536 | 兼容性好 | OpenAI |
| Cohere Embed | 1024 | 多语言优化 | Cohere |
| BGE | 1024 | 开源可本地部署 | BAAI |

#### Embedding + Vector Store 实现

```python
from openai import OpenAI
import chromadb

class VectorMemory:
    """向量记忆系统"""
    
    def __init__(self, collection_name: str = "memories"):
        self.client = OpenAI()
        self.vector_store = chromadb.Client()
        self.collection = self.vector_store.get_or_create_collection(
            name=collection_name
        )
    
    async def add_memory(
        self,
        content: str,
        memory_type: str = "general",
        user_id: str = "default"
    ) -> str:
        """添加记忆"""
        # 生成向量
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=content
        )
        embedding = response.data[0].embedding
        
        # 存储
        memory_id = generate_id()
        self.collection.add(
            ids=[memory_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                "type": memory_type,
                "user_id": user_id,
                "created_at": datetime.now().isoformat()
            }]
        )
        return memory_id
    
    async def search_memories(
        self,
        query: str,
        user_id: str = "default",
        top_k: int = 5
    ) -> List[dict]:
        """搜索相关记忆"""
        # 查询向量
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=query
        )
        query_embedding = response.data[0].embedding
        
        # 搜索
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"user_id": user_id}
        )
        
        return [
            {
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            }
            for i in range(len(results["ids"][0]))
        ]
```

---

### 理论四：RAG（检索增强生成）架构

> **💡 KEY INSIGHT**
> RAG = Retrieval（检索）+ Augmented（增强）+ Generation（生成）。它的核心思想是：让 LLM 在回答问题前，先从记忆系统中检索相关信息，然后用这些信息来增强回复的质量。

#### RAG 工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│                         RAG 流程                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  用户问题: "我上周完成的那个项目叫什么名字？"                      │
│                                                                  │
│                         ↓                                       │
│                                                                  │
│  ┌─────────────────┐                                            │
│  │   1. Query      │  将问题转换为向量                            │
│  │   Encoding      │  query_vector = embed(question)             │
│  └─────────────────┘                                            │
│                         ↓                                       │
│  ┌─────────────────┐                                            │
│  │   2. Retrieval  │  从向量数据库检索相关记忆                   │
│  │                 │  memories = vector_db.search(query_vector)  │
│  └─────────────────┘                                            │
│                         ↓                                       │
│  ┌─────────────────┐                                            │
│  │   3. Rerank     │  对检索结果重新排序                          │
│  │   (可选)        │  ranked = rerank(question, memories)         │
│  └─────────────────┘                                            │
│                         ↓                                       │
│  ┌─────────────────┐                                            │
│  │   4. Synthesize │  构建增强 prompt                            │
│  │                 │  prompt = system + memories + question      │
│  └─────────────────┘                                            │
│                         ↓                                       │
│  ┌─────────────────┐                                            │
│  │   5. Generate   │  LLM 生成最终回复                           │
│  │                 │  response = llm(prompt)                    │
│  └─────────────────┘                                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

#### RAG Prompt 模板

```python
RAG_SYSTEM_PROMPT = """你是一个有帮助的 AI 助手。

你可以访问用户的历史记忆信息，这些信息来自可靠的检索系统。

当回答问题时：
1. 优先使用提供的记忆信息
2. 如果记忆信息不完整，结合你的知识补充
3. 如果记忆信息与问题无关，直接回答问题
4. 如果记忆信息矛盾，指出矛盾并给出最可能的答案

记忆信息:
{memories}

用户问题: {question}

请基于以上信息给出回答："""
```

#### 混合检索策略

单纯的向量检索有时不够精确，需要结合其他检索方式：

**1. 向量检索（Semantic Search）**
```
优点：理解语义，能找到表述不同但意思相同的记忆
缺点：不擅长精确匹配（如查找日期、数字）
```

**2. 关键词检索（BM25/TF-IDF）**
```
优点：精确匹配关键词
缺点：不理解语义
```

**3. 混合检索**
```python
async def hybrid_search(query: str, top_k: int = 10) -> List[dict]:
    """混合搜索：结合向量和关键词"""
    
    # 向量检索
    vector_results = await vector_search(query, top_k)
    
    # 关键词检索
    keyword_results = await keyword_search(query, top_k)
    
    # 融合结果（Reciprocal Rank Fusion）
    fused_scores = {}
    
    for result in vector_results:
        fused_scores[result["id"]] = result["score"] * 0.6
    
    for rank, result in enumerate(keyword_results):
        doc_id = result["id"]
        fused_scores[doc_id] = fused_scores.get(doc_id, 0) + (1 / (rank + 1)) * 0.4
    
    # 按融合分数排序
    sorted_ids = sorted(fused_scores.keys(), key=lambda x: fused_scores[x], reverse=True)
    
    return [get_memory_by_id(id) for id in sorted_ids[:top_k]]
```

---

## 🐛 常见坑

### 🐛 坑1：把所有历史对话都当作记忆存储

**问题现象**：
记忆库迅速膨胀，检索质量下降，LLM 被无关的旧对话干扰。

**根本原因**：
没有对记忆进行筛选和摘要，直接存储所有对话。

**解决方案**：
1. 只存储"重要"的信息（用户偏好、关键决策等）
2. 定期对记忆进行摘要压缩
3. 设置记忆的 TTL（Time To Live）

```python
class MemoryManager:
    """记忆管理器"""
    
    # 记忆重要性评分
    IMPORTANCE_KEYWORDS = {
        "重要": 5, "记住": 5, "偏好": 4, "喜欢": 3, "讨厌": 3,
        "决定": 4, "计划": 3, "项目": 3, "任务": 2
    }
    
    def should_remember(self, message: dict) -> bool:
        """判断是否应该存储为记忆"""
        content = message.get("content", "").lower()
        
        # 1. 检查是否包含重要关键词
        for keyword, score in self.IMPORTANCE_KEYWORDS.items():
            if keyword in content:
                return True
        
        # 2. 检查消息长度（太短的消息通常不重要）
        if len(content) < 10:
            return False
        
        # 3. 检查是否是用户明确要求的
        if message.get("role") == "user" and any(
            phrase in content for phrase in ["记住", "别忘了", "以后都"]
        ):
            return True
        
        return False
    
    async def store_with_importance(self, message: dict) -> None:
        """根据重要性存储记忆"""
        if self.should_remember(message):
            await self.long_term_memory.add(
                content=message["content"],
                metadata={"importance": "high"}
            )
```

---

### 🐛 坑2：向量检索时忽略元数据过滤

**问题现象**：
检索出其他用户的记忆，或检索到过时的、不相关的信息。

**根本原因**：
检索时没有使用元数据进行过滤。

**解决方案**：
1. 存储时添加完整的元数据（user_id、创建时间、类型等）
2. 检索时必须传入 user_id 过滤
3. 对时间敏感的记忆添加过期时间

```python
# ❌ 错误：没有元数据过滤
results = collection.query(
    query_embeddings=[query_vector],
    n_results=10
)
# 可能返回其他用户的记忆！

# ✅ 正确：添加元数据过滤
results = collection.query(
    query_embeddings=[query_vector],
    n_results=10,
    where={
        "user_id": current_user_id,  # 必须过滤
        "expires_at": {"$gte": datetime.now().isoformat()}  # 过滤过期
    }
)
```

---

### 🐛 坑3：RAG 检索结果与问题不匹配

**问题现象**：
检索到的记忆与用户问题表面相关但实质无关，导致 LLM 生成误导性回答。

**根本原因**：
向量相似度不等于问答匹配度。

**解决方案**：
1. 添加 Rerank 步骤，重新排序检索结果
2. 使用更精细的 prompt 指导 LLM 判断相关性
3. 设置相似度阈值，过低则不使用

```python
from sentence_transformers import CrossEncoder

class Reranker:
    """检索结果重排序"""
    
    def __init__(self):
        self.model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    
    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: int = 5
    ) -> List[dict]:
        """
        对检索结果进行重排序
        
        Args:
            query: 用户问题
            documents: 检索到的文档列表
            top_k: 返回前 k 个
        
        Returns:
            重排序后的结果，包含相关性分数
        """
        # 计算每对 (query, document) 的相关性分数
        scores = self.model.predict([(query, doc) for doc in documents])
        
        # 按分数排序
        ranked = sorted(
            zip(documents, scores),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {"content": doc, "relevance_score": float(score)}
            for doc, score in ranked[:top_k]
        ]

# 使用示例
initial_results = await vector_memory.search("咖啡偏好")
reranked = await reranker.rerank(user_question, [r["content"] for r in initial_results])

# 过滤低相关性结果
relevant = [r for r in reranked if r["relevance_score"] > 0.5]
```

---

### 🐛 坑4：记忆更新导致的信息不一致

**问题现象**：
用户说"我的邮箱改了"，但 Agent 仍然使用旧的邮箱。

**根本原因**：
向量数据库的更新机制不完善，旧记忆仍然被检索到。

**解决方案**：
1. 使用"软删除"或版本号机制
2. 定期清理矛盾的记忆
3. 优先使用最新添加的记忆

```python
class MemoryManager:
    """带版本控制的记忆管理"""
    
    async def update_memory(self, memory_id: str, new_content: str) -> None:
        """更新记忆（实际上是标记旧记忆+添加新记忆）"""
        # 1. 软删除旧记忆
        old_memory = self.collection.get(ids=[memory_id])
        if old_memory["documents"]:
            # 标记为已过期
            self.collection.update(
                ids=[memory_id],
                metadatas=[{
                    **old_memory["metadatas"][0],
                    "deleted": True,
                    "deleted_at": datetime.now().isoformat()
                }]
            )
        
        # 2. 添加新记忆
        await self.add_memory(
            content=new_content,
            metadata={
                "supersedes": memory_id,  # 关联旧记忆
                "version": old_memory["metadatas"][0].get("version", 0) + 1
            }
        )
    
    async def search_with_dedup(self, query: str, user_id: str) -> List[dict]:
        """去重的记忆搜索"""
        results = await self.vector_search(query, user_id)
        
        seen_content = set()
        deduped = []
        
        for r in results:
            # 检查是否是已删除记忆的替代
            supersedes = r["metadata"].get("supersedes")
            if supersedes and supersedes in seen_content:
                continue
            
            seen_content.add(r["id"])
            deduped.append(r)
        
        return deduped
```

---

## 💻 代码

### 代码结构

```
day-10-memory-agent-theory/
├── README.md           # 本文档
├── code.py             # 核心代码实现
└── demo.html           # 交互式演示页面
```

### code.py 完整实现

```python
"""
Day 10: Memory Agent 理论 - 代码实现

本文件演示了记忆系统的核心组件：
1. 短时记忆管理
2. 长时记忆与向量存储
3. RAG 检索流程
4. 多层次记忆系统
"""

import json
import time
import asyncio
from typing import Any, Callable, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import hashlib


# =============================================================================
# 第一部分：短时记忆（SimpleConversationMemory）
# =============================================================================

class ShortTermMemory:
    """
    短时记忆 - 管理当前会话的对话历史
    
    使用简单的列表存储，适合单会话场景
    """
    
    def __init__(self, max_messages: int = 100, max_tokens: int = 64000):
        self.messages: List[Dict[str, str]] = []
        self.max_messages = max_messages
        self.max_tokens = max_tokens
    
    def add_message(self, role: str, content: str) -> None:
        """添加消息"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self._trim_if_needed()
    
    def get_recent(self, n: int = 10) -> List[Dict[str, str]]:
        """获取最近 n 条消息"""
        return self.messages[-n:]
    
    def get_all(self) -> List[Dict[str, str]]:
        """获取所有消息"""
        return self.messages.copy()
    
    def clear(self) -> None:
        """清空短时记忆"""
        self.messages.clear()
    
    def _trim_if_needed(self) -> None:
        """如果超出容量则裁剪"""
        if len(self.messages) > self.max_messages:
            # 保留系统消息和最近的消息
            system_msgs = [m for m in self.messages if m["role"] == "system"]
            recent_msgs = self.messages[-self.max_messages:]
            
            # 确保系统消息不被删除
            non_system_recent = [m for m in recent_msgs if m["role"] != "system"]
            self.messages = system_msgs + non_system_recent[-self.max_messages + len(system_msgs):]
    
    def estimate_tokens(self) -> int:
        """估算当前 tokens 数量（简单估算：每4个字符约1个token）"""
        return sum(len(m["content"]) // 4 for m in self.messages)
    
    def to_context_string(self) -> str:
        """转换为上下文字符串"""
        return "\n".join([
            f"{m['role']}: {m['content']}"
            for m in self.messages
        ])


# =============================================================================
# 第二部分：长时记忆（LongTermMemory with Vector Store）
# =============================================================================

@dataclass
class Memory:
    """记忆单元"""
    id: str
    content: str
    memory_type: str  # "preference", "fact", "task", "context"
    user_id: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    importance: int = 1  # 1-5
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "memory_type": self.memory_type,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "importance": self.importance,
            "metadata": self.metadata
        }


class MockVectorStore:
    """
    模拟向量存储（实际项目中替换为 Chroma/Pinecone 等）
    
    使用简单的词袋模型计算相似度，仅用于演示
    """
    
    def __init__(self):
        self.memories: Dict[str, Memory] = {}
    
    def _compute_similarity(self, text1: str, text2: str) -> float:
        """简单的词重叠相似度"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = words1 & words2
        union = words1 | words2
        return len(intersection) / len(union)
    
    def add(self, memory: Memory, embedding: List[float] = None) -> None:
        """添加记忆"""
        self.memories[memory.id] = memory
    
    def search(
        self,
        query: str,
        user_id: str,
        top_k: int = 5,
        memory_type: str = None
    ) -> List[Tuple[Memory, float]]:
        """
        搜索相关记忆
        
        Returns:
            (memory, similarity_score) 列表
        """
        results = []
        
        for memory in self.memories.values():
            # 元数据过滤
            if memory.user_id != user_id:
                continue
            if memory_type and memory.memory_type != memory_type:
                continue
            
            # 计算相似度
            score = self._compute_similarity(query, memory.content)
            results.append((memory, score))
        
        # 按相似度排序
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results[:top_k]
    
    def get(self, memory_id: str) -> Optional[Memory]:
        """获取单条记忆"""
        return self.memories.get(memory_id)
    
    def delete(self, memory_id: str) -> bool:
        """删除记忆"""
        if memory_id in self.memories:
            del self.memories[memory_id]
            return True
        return False
    
    def update(self, memory: Memory) -> None:
        """更新记忆"""
        if memory.id in self.memories:
            memory.updated_at = datetime.now()
            self.memories[memory.id] = memory


class LongTermMemory:
    """
    长时记忆管理器
    
    负责记忆的添加、检索、更新和删除
    """
    
    def __init__(self, vector_store: MockVectorStore = None):
        self.vector_store = vector_store or MockVectorStore()
    
    def _generate_id(self, content: str) -> str:
        """生成记忆 ID"""
        return hashlib.md5(
            f"{content}{time.time()}".encode()
        ).hexdigest()[:16]
    
    async def add(
        self,
        content: str,
        memory_type: str = "general",
        user_id: str = "default",
        importance: int = 1,
        metadata: Dict[str, Any] = None
    ) -> Memory:
        """添加新记忆"""
        memory = Memory(
            id=self._generate_id(content),
            content=content,
            memory_type=memory_type,
            user_id=user_id,
            importance=importance,
            metadata=metadata or {}
        )
        
        self.vector_store.add(memory)
        return memory
    
    async def search(
        self,
        query: str,
        user_id: str = "default",
        top_k: int = 5,
        memory_type: str = None,
        min_importance: int = 1
    ) -> List[Memory]:
        """搜索相关记忆"""
        results = self.vector_store.search(
            query=query,
            user_id=user_id,
            top_k=top_k * 2,  # 获取更多以便过滤
            memory_type=memory_type
        )
        
        filtered = [
            (mem, score) for mem, score in results
            if mem.importance >= min_importance
        ]
        
        return [mem for mem, _ in filtered[:top_k]]
    
    async def get_preferences(self, user_id: str) -> List[Memory]:
        """获取用户偏好"""
        return await self.search(
            query="",
            user_id=user_id,
            memory_type="preference",
            top_k=20
        )
    
    async def get_facts(self, user_id: str) -> List[Memory]:
        """获取用户事实"""
        return await self.search(
            query="",
            user_id=user_id,
            memory_type="fact",
            top_k=50
        )
    
    async def update_preference(
        self,
        user_id: str,
        key: str,
        value: str
    ) -> Memory:
        """更新偏好（实际上是添加新记忆标记为更新）"""
        new_memory = await self.add(
            content=f"用户偏好更新: {key} = {value}",
            memory_type="preference",
            user_id=user_id,
            importance=5,
            metadata={"preference_key": key, "preference_value": value}
        )
        return new_memory


# =============================================================================
# 第三部分：RAG（检索增强生成）
# =============================================================================

class RAGRetriever:
    """
    RAG 检索器
    
    负责从记忆系统中检索相关信息
    """
    
    def __init__(self, long_term_memory: LongTermMemory):
        self.memory = long_term_memory
        self.system_prompt_template = """你是一个有帮助的 AI 助手。

你可以访问用户的历史记忆信息。回答时请：
1. 优先使用提供的记忆信息
2. 如果记忆信息不完整或不存在，据实告知
3. 如果多个记忆信息矛盾，指出矛盾
4. 基于记忆信息给出个性化回答

可用记忆信息:
{memories}

用户问题: {question}

请给出回答："""
    
    async def retrieve(self, query: str, user_id: str = "default") -> str:
        """
        检索相关信息并构建上下文
        
        Returns:
            格式化的记忆上下文字符串
        """
        memories = await self.memory.search(query, user_id, top_k=5)
        
        if not memories:
            return "（无相关记忆信息）"
        
        formatted = []
        for i, mem in enumerate(memories, 1):
            time_str = mem.created_at.strftime("%Y-%m-%d")
            formatted.append(
                f"[{i}] ({mem.memory_type}, {time_str}): {mem.content}"
            )
        
        return "\n".join(formatted)
    
    def build_rag_prompt(
        self,
        query: str,
        memories_context: str
    ) -> str:
        """构建 RAG 增强的 prompt"""
        return self.system_prompt_template.format(
            memories=memories_context,
            question=query
        )
    
    async def get_response_context(
        self,
        query: str,
        user_id: str = "default"
    ) -> Tuple[str, str]:
        """
        获取完整的 RAG 上下文
        
        Returns:
            (memories_context, full_prompt)
        """
        memories_context = await self.retrieve(query, user_id)
        full_prompt = self.build_rag_prompt(query, memories_context)
        return memories_context, full_prompt


# =============================================================================
# 第四部分：多层次记忆系统
# =============================================================================

class MemoryType(Enum):
    """记忆类型枚举"""
    CONVERSATION = "conversation"  # 对话历史
    PREFERENCE = "preference"      # 用户偏好
    FACT = "fact"                  # 事实信息
    TASK = "task"                 # 任务记录
    CONTEXT = "context"           # 上下文信息


class MemoryManager:
    """
    统一记忆管理器
    
    整合短时记忆和长时记忆，提供统一接口
    """
    
    def __init__(self):
        self.short_term = ShortTermMemory(max_messages=100)
        self.long_term = LongTermMemory()
        self.rag = RAGRetriever(self.long_term)
    
    # ==================== 短时记忆操作 ====================
    
    def add_message(self, role: str, content: str) -> None:
        """添加对话消息到短时记忆"""
        self.short_term.add_message(role, content)
    
    def get_conversation_context(self, n: int = 10) -> str:
        """获取最近 n 条对话"""
        messages = self.short_term.get_recent(n)
        return "\n".join([f"{m['role']}: {m['content']}" for m in messages])
    
    def clear_short_term(self) -> None:
        """清空短时记忆"""
        self.short_term.clear()
    
    # ==================== 长时记忆操作 ====================
    
    async def remember(
        self,
        content: str,
        memory_type: str = "general",
        importance: int = 1,
        user_id: str = "default"
    ) -> Memory:
        """存储重要信息到长时记忆"""
        return await self.long_term.add(
            content=content,
            memory_type=memory_type,
            user_id=user_id,
            importance=importance
        )
    
    async def recall(
        self,
        query: str,
        user_id: str = "default"
    ) -> List[Memory]:
        """检索长时记忆"""
        return await self.long_term.search(query, user_id)
    
    async def get_preferences(self, user_id: str = "default") -> List[Memory]:
        """获取用户偏好"""
        return await self.long_term.get_preferences(user_id)
    
    # ==================== 增强回复 ====================
    
    async def enhance_with_memory(
        self,
        query: str,
        user_id: str = "default"
    ) -> Tuple[str, List[Memory]]:
        """
        使用记忆增强查询
        
        Returns:
            (增强后的 prompt, 使用的记忆列表)
        """
        memories = await self.long_term.search(query, user_id, top_k=5)
        
        if not memories:
            return query, []
        
        # 构建记忆上下文
        memory_context = "参考信息：\n"
        for mem in memories:
            memory_context += f"- {mem.content}\n"
        
        enhanced = f"{memory_context}\n用户问题：{query}"
        return enhanced, memories


# =============================================================================
# 第五部分：示例工具 - 记忆操作
# =============================================================================

async def remember_tool(content: str, memory_type: str = "general", importance: int = 1) -> dict:
    """
    存储记忆的工具
    """
    manager = get_memory_manager()  # 获取全局实例
    
    memory = await manager.remember(
        content=content,
        memory_type=memory_type,
        importance=importance
    )
    
    return {
        "success": True,
        "message": f"已记住: {content}",
        "memory_id": memory.id
    }


async def recall_tool(query: str) -> dict:
    """
    检索记忆的工具
    """
    manager = get_memory_manager()
    memories = await manager.recall(query)
    
    return {
        "success": True,
        "count": len(memories),
        "memories": [
            {
                "id": m.id,
                "content": m.content,
                "type": m.memory_type,
                "created": m.created_at.isoformat()
            }
            for m in memories
        ]
    }


# =============================================================================
# 第六部分：演示
# =============================================================================

# 全局记忆管理器实例
_memory_manager: Optional[MemoryManager] = None

def get_memory_manager() -> MemoryManager:
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager


async def demo_short_term_memory():
    """演示短时记忆"""
    print("=" * 60)
    print("🧠 短时记忆演示")
    print("=" * 60)
    
    stm = ShortTermMemory(max_messages=10)
    
    # 添加对话
    stm.add_message("user", "我叫张三，在北京工作。")
    stm.add_message("assistant", "好的，张三，很高兴认识你！")
    stm.add_message("user", "我喜欢喝美式咖啡，不加糖。")
    stm.add_message("assistant", "记住了，你喜欢美式咖啡，不加糖。")
    
    print("\n📝 当前对话历史:")
    for msg in stm.get_all():
        print(f"  {msg['role']}: {msg['content']}")
    
    print(f"\n📊 Token 估算: {stm.estimate_tokens()}")
    
    print("\n📜 最近 2 条消息:")
    for msg in stm.get_recent(2):
        print(f"  {msg['role']}: {msg['content']}")


async def demo_long_term_memory():
    """演示长时记忆"""
    print("\n" + "=" * 60)
    print("💾 长时记忆演示")
    print("=" * 60)
    
    ltm = LongTermMemory()
    
    # 存储用户信息
    await ltm.add("用户姓名：张三", "fact", importance=5)
    await ltm.add("工作地点：北京", "fact", importance=4)
    await ltm.add("咖啡偏好：美式咖啡，不加糖", "preference", importance=5)
    await ltm.add("常去咖啡店：星巴克", "fact", importance=3)
    await ltm.add("项目：正在开发一个 AI Agent", "context", importance=4)
    
    # 检索
    print("\n🔍 搜索 '咖啡' 相关记忆:")
    results = await ltm.search("咖啡")
    for mem in results:
        print(f"  [{mem.memory_type}] {mem.content} (importance: {mem.importance})")
    
    print("\n🔍 搜索 '工作' 相关记忆:")
    results = await ltm.search("工作")
    for mem in results:
        print(f"  [{mem.memory_type}] {mem.content}")
    
    print("\n🔍 获取所有偏好:")
    prefs = await ltm.get_preferences("default")
    for pref in prefs:
        print(f"  {pref.content}")


async def demo_rag():
    """演示 RAG"""
    print("\n" + "=" * 60)
    print("🔍 RAG 检索增强演示")
    print("=" * 60)
    
    manager = get_memory_manager()
    
    # 存储一些记忆
    await manager.remember("用户张三喜欢美式咖啡，不加糖", "preference", importance=5)
    await manager.remember("张三目前在百度工作，担任高级工程师", "fact", importance=5)
    await manager.remember("张三正在学习 AI Agent 开发", "context", importance=4)
    
    # RAG 查询
    query = "我叫什么名字？喜欢喝什么咖啡？"
    print(f"\n💬 用户问题: {query}")
    
    enhanced, memories = await manager.enhance_with_memory(query)
    print(f"\n📋 检索到的记忆: {len(memories)} 条")
    for mem in memories:
        print(f"  - [{mem.memory_type}] {mem.content}")
    
    print(f"\n✨ 增强后的查询:\n{enhanced[:200]}...")


async def demo_memory_manager():
    """演示统一记忆管理器"""
    print("\n" + "=" * 60)
    print("🔧 统一记忆管理器演示")
    print("=" * 60)
    
    manager = get_memory_manager()
    
    # 1. 短时记忆：添加对话
    manager.add_message("user", "我叫李四，在上海工作。")
    manager.add_message("assistant", "好的李四，你在上海工作。")
    
    print("\n📝 短时记忆（对话历史）:")
    print(manager.get_conversation_context())
    
    # 2. 长时记忆：存储重要信息
    await manager.remember("李四喜欢喝茶，不喜欢碳酸饮料", "preference", importance=5)
    await manager.remember("李四在阿里巴巴工作", "fact", importance=5)
    
    print("\n📝 长时记忆（偏好）:")
    prefs = await manager.get_preferences()
    for p in prefs:
        print(f"  {p.content}")


async def main():
    """主演示函数"""
    print("\n" + "=" * 60)
    print("🧠 Day 10: Memory Agent 理论 - 代码演示")
    print("=" * 60)
    
    await demo_short_term_memory()
    await demo_long_term_memory()
    await demo_rag()
    await demo_memory_manager()
    
    print("\n" + "=" * 60)
    print("✅ 演示完成")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
```

---

## ✅ 验收标准

### 基础验收（必须完成）

- [ ] **1.1** 理解短时记忆和长时记忆的区别和各自用途
- [ ] **1.2** 能够实现基本的 ShortTermMemory 类
- [ ] **1.3** 能够实现基本的 LongTermMemory 类
- [ ] **1.4** 理解向量检索（Vector Search）的基本原理
- [ ] **1.5** 理解 RAG 的工作流程

### 进阶验收（建议完成）

- [ ] **2.1** 能够实现带元数据过滤的记忆检索
- [ ] **2.2** 能够实现记忆的重要性和优先级机制
- [ ] **2.3** 能够实现 Rerank 优化检索结果
- [ ] **2.4** 理解混合检索（向量+关键词）的优势
- [ ] **2.5** 能够实现跨会话的记忆持久化

### 高级验收（挑战完成）

- [ ] **3.1** 能够实现记忆的自动摘要和压缩
- [ ] **3.2** 能够实现记忆的矛盾检测和解决
- [ ] **3.3** 能够实现基于时间的记忆衰减机制
- [ ] **3.4** 理解并实现 Memory Agent 的自我反思能力
- [ ] **3.5** 能够设计多模态记忆系统（文本+图像+音频）

---

## 🎮 演示

打开 `demo.html` 查看交互式演示页面。

演示功能：
- 短时记忆 vs 长时记忆
- 记忆检索流程
- RAG 增强效果
- 记忆重要性设置

---

## 📚 延伸阅读

1. **OpenAI Embeddings Guide**: https://platform.openai.com/docs/guides/embeddings
2. **Pinecone RAG Guide**: https://docs.pinecone.io/docs/rag
3. **LangChain Memory**: https://python.langchain.com/docs/modules/memory/

---

## 🔗 关联章节

- **上一节**: Day 9 - Tool Agent 实战
- **下一节**: Day 11 - Memory Agent RAG 实战

---

*© AI Agent 课程 - 第2周第1部分*
