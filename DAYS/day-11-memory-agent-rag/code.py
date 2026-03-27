#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Day 11: Memory Agent实战 — 用向量数据库实现RAG
=================================================
本代码演示如何使用ChromaDB构建一个完整的向量记忆Agent。

核心概念：
1. ChromaDB：轻量级向量数据库，存储文本的向量表示
2. Embedding：将文本转换为数字向量（语义相近的文本→相近的向量）
3. RAG：检索增强生成 = 检索相关记忆 → 注入Prompt → LLM回答

作者：AI Agent课程
"""

import time
import uuid
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional

# ============================================================
# 理论讲解：为什么需要向量数据库？
# ============================================================
#
# 传统关键词搜索的问题：
#   用户搜索"机器学习教程"
#   → 只能找到包含"机器学习"和"教程"这两个词的文章
#   → 找不到"深度学习入门指南"（没有这两个词，但内容高度相关）
#
# 向量搜索的原理：
#   1. 将每篇文章转换为一个向量（数字列表）
#      "机器学习教程" → [0.12, -0.34, 0.78, 0.21, ...]
#      "深度学习入门指南" → [0.11, -0.33, 0.80, 0.19, ...] ← 和上面很接近！
#      "Python编程" → [-0.89, 0.21, -0.05, 0.67, ...] ← 和上面差距大
#
#   2. 搜索时，把查询词也转换成向量
#      "机器学习教程" → [0.12, -0.34, 0.78, 0.21, ...]
#
#   3. 在向量空间中找"距离最近"的文章
#      → 找到了"深度学习入门指南"（距离0.03，非常近！）
#
# 这就是"语义搜索"——理解词语的含义，而不是机械匹配文字

# ============================================================
# 第一部分：ChromaDB基础操作
# ============================================================

def demo_chromadb_basic():
    """
    ChromaDB基础操作演示
    展示如何：创建数据库、添加数据、查询数据
    """
    print("\n" + "="*60)
    print("📦 第一部分：ChromaDB基础操作")
    print("="*60)
    
    # 尝试导入ChromaDB
    try:
        import chromadb
        print("✅ ChromaDB已安装")
    except ImportError:
        print("❌ ChromaDB未安装，请运行：pip install chromadb")
        print("Demo模式将使用模拟数据继续演示...")
        return None
    
    # 创建持久化客户端（数据会保存在当前目录的chromadb_data文件夹）
    # 如果目录不存在会自动创建
    db_path = "./day11_chromadb_data"
    os.makedirs(db_path, exist_ok=True)
    
    # 如果之前运行过，先清理（避免ID冲突）
    try:
        client = chromadb.PersistentClient(path=db_path)
        # 删除旧的collection（如果存在）
        try:
            client.delete_collection(name="memories")
            print("🗑️  已清理旧的memories集合")
        except:
            pass
    except Exception as e:
        print(f"创建客户端时出错: {e}")
        return None
    
    # 创建一个名为"memories"的Collection（集合）
    # Collection就像数据库中的一张表
    try:
        collection = client.create_collection(
            name="memories",
            metadata={"description": "我的个人记忆库"}
        )
        print("✅ 创建Collection成功: memories")
    except Exception as e:
        print(f"创建Collection失败: {e}")
        return None
    
    # 添加一些示例记忆
    # ChromaDB会自动将文本转换为向量（使用内置的embedding模型）
    sample_memories = [
        {
            "id": "mem_001",
            "text": "今天学习了Python的列表推导式，可以用一行代码生成列表",
            "metadata": {"topic": "Python", "date": "2024-01-15"}
        },
        {
            "id": "mem_002",
            "text": "机器学习中的梯度下降算法用于寻找损失函数的最小值",
            "metadata": {"topic": "ML", "date": "2024-01-16"}
        },
        {
            "id": "mem_003",
            "text": "我正在开发一个个人博客网站，使用Flask作为后端框架",
            "metadata": {"topic": "Project", "date": "2024-01-17"}
        },
        {
            "id": "mem_004",
            "text": "深度学习的核心是神经网络，通过反向传播算法更新权重",
            "metadata": {"topic": "DeepLearning", "date": "2024-01-18"}
        },
        {
            "id": "mem_005",
            "text": "Git是一个分布式版本控制系统，可以追踪代码的变化",
            "metadata": {"topic": "Tools", "date": "2024-01-19"}
        },
    ]
    
    # 批量添加记忆（比逐条添加效率高很多）
    collection.add(
        documents=[m["text"] for m in sample_memories],
        ids=[m["id"] for m in sample_memories],
        metadatas=[m["metadata"] for m in sample_memories]
    )
    print(f"✅ 成功添加 {len(sample_memories)} 条记忆")
    
    # 查询记忆
    # ChromaDB会自动把查询文本也转换成向量，然后在向量空间中搜索相似的记忆
    queries = [
        "Python编程相关的内容",
        "神经网络和深度学习",
        "我的个人项目是什么"
    ]
    
    for query in queries:
        print(f"\n🔍 查询: {query}")
        results = collection.query(
            query_texts=[query],
            n_results=3,  # 返回最相似的3条
            include=["documents", "metadatas", "distances"]
        )
        
        # 解析结果
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                mem_id = results["ids"][0][i]
                text = results["documents"][0][i]
                distance = results["distances"][0][i]
                metadata = results["metadatas"][0][i]
                
                # 距离越小越相似，通常 < 1.0 表示比较相关
                similarity = max(0, 1 - distance/2) * 100  # 转换为百分比
                print(f"   [{mem_id}] 相似度: {similarity:.1f}%")
                print(f"       主题: {metadata.get('topic', 'N/A')}")
                print(f"       内容: {text[:50]}...")
        else:
            print("   没有找到相关的记忆")
    
    return client, collection


# ============================================================
# 第二部分：MemoryAgent完整实现
# ============================================================

class MemoryAgent:
    """
    记忆Agent：带有向量数据库记忆的AI对话Agent
    
    核心能力：
    1. add_memory()   - 向记忆库添加新的记忆
    2. retrieve()     - 根据语义相似度检索记忆
    3. chat()         - 结合记忆进行对话（RAG）
    
    工作流程：
    用户输入 → 检索相关记忆 → 构建增强Prompt → LLM生成回答
    """
    
    def __init__(
        self,
        name: str = "记忆助手",
        db_path: str = "./day11_memory_agent",
        top_k: int = 3,
        use_openai: bool = False,
        openai_api_key: str = None
    ):
        """
        初始化记忆Agent
        
        Args:
            name: Agent名称
            db_path: ChromaDB数据存储路径
            top_k: 每次检索返回的最相似记忆数量
            use_openai: 是否使用OpenAI的API（False则用Demo模式）
            openai_api_key: OpenAI API密钥
        """
        self.name = name
        self.top_k = top_k
        self.use_openai = use_openai and bool(openai_api_key)
        self.openai_api_key = openai_api_key
        
        print(f"\n🤖 初始化 {self.name}")
        print(f"   数据库路径: {db_path}")
        print(f"   检索Top-K: {top_k}")
        print(f"   运行模式: {'OpenAI' if self.use_openai else 'Demo（模拟）'}")
        
        # 初始化ChromaDB
        self._init_vector_store(db_path)
        
        # 统计信息
        self.message_count = 0
    
    def _init_vector_store(self, db_path: str):
        """
        初始化向量数据库
        如果ChromaDB不可用，使用内存模拟
        """
        try:
            import chromadb
            os.makedirs(db_path, exist_ok=True)
            
            self.client = chromadb.PersistentClient(path=db_path)
            
            # 尝试删除旧collection以避免ID冲突（仅用于演示）
            try:
                self.client.delete_collection(name="memory_store")
            except:
                pass
            
            # 创建记忆存储的Collection
            # 使用all-MiniLM-L6-v2模型作为embedding函数（轻量、快速、效果好）
            from chromadb.utils import embedding_functions
            embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
            
            self.collection = self.client.create_collection(
                name="memory_store",
                embedding_function=embedding_fn,
                metadata={"description": "记忆Agent的记忆库"}
            )
            
            self.use_chromadb = True
            print("✅ 向量数据库初始化成功（ChromaDB + MiniLM-L6）")
            
        except ImportError:
            print("⚠️  ChromaDB未安装，使用内存模拟模式")
            self.use_chromadb = False
            self.collection = None
            self.client = None
            # 内存模拟：简单的字符串列表 + 模糊匹配
            self._memory_store: List[Dict] = []
            
        except Exception as e:
            print(f"⚠️  向量数据库初始化失败: {e}，使用内存模拟模式")
            self.use_chromadb = False
            self.collection = None
            self.client = None
            self._memory_store: List[Dict] = []
    
    def add_memory(self, text: str, metadata: Dict = None) -> str:
        """
        添加一条记忆到记忆库
        
        在RAG系统中，这条记忆会在未来的检索中被找到并作为上下文使用。
        
        Args:
            text: 记忆的文本内容（核心！）
            metadata: 可选的元数据（如来源、时间、标签等）
                     元数据不会影响搜索，但会随结果一起返回
        
        Returns:
            memory_id: 生成的唯一记忆ID
        """
        memory_id = f"mem_{uuid.uuid4().hex[:8]}_{int(time.time())}"
        
        if self.use_chromadb:
            # ChromaDB模式：添加向量
            self.collection.add(
                documents=[text],
                ids=[memory_id],
                metadatas=[metadata] if metadata else None
            )
        else:
            # 模拟模式：简单的内存存储
            self._memory_store.append({
                "id": memory_id,
                "text": text,
                "metadata": metadata or {}
            })
        
        print(f"✅ 记忆已添加 [{memory_id}]: {text[:60]}{'...' if len(text) > 60 else ''}")
        return memory_id
    
    def add_memories_batch(self, memories: List[Dict]) -> List[str]:
        """
        批量添加多条记忆（比逐条添加快10-100倍）
        
        Args:
            memories: 记忆列表，每项包含:
                     - text: 记忆文本
                     - metadata: (可选) 元数据
        
        Returns:
            添加的记忆ID列表
        """
        ids = []
        texts = []
        metas = []
        
        for m in memories:
            mem_id = f"mem_{uuid.uuid4().hex[:8]}_{int(time.time())}"
            ids.append(mem_id)
            texts.append(m["text"])
            metas.append(m.get("metadata"))
        
        if self.use_chromadb:
            self.collection.add(
                documents=texts,
                ids=ids,
                metadatas=metas
            )
        else:
            for i, text in enumerate(texts):
                self._memory_store.append({
                    "id": ids[i],
                    "text": text,
                    "metadata": metas[i] or {}
                })
        
        print(f"✅ 批量添加 {len(memories)} 条记忆完成")
        return ids
    
    def retrieve(self, query: str, top_k: int = None, threshold: float = 1.0) -> List[Dict]:
        """
        检索与查询最相关的记忆
        
        这是RAG的核心步骤：
        1. 将查询转换为向量
        2. 在向量空间中找最相似的记忆
        3. 返回最相关的top_k条
        
        Args:
            query: 查询文本（可以是问题、关键词、或任何需要检索的内容）
            top_k: 返回的记忆数量（默认使用初始化时的self.top_k）
            threshold: 距离阈值，超过这个阈值的记忆会被过滤掉
                      距离越小越相似，< 0.5 表示非常相似，< 1.0 表示比较相似
        
        Returns:
            记忆列表，每项包含: id, text, distance, metadata
            按相似度从高到低排序
        """
        if top_k is None:
            top_k = self.top_k
        
        if self.use_chromadb:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            memories = []
            if results["ids"] and results["ids"][0]:
                for i in range(len(results["ids"][0])):
                    distance = results["distances"][0][i]
                    if distance < threshold:
                        memories.append({
                            "id": results["ids"][0][i],
                            "text": results["documents"][0][i],
                            "distance": distance,
                            "metadata": results["metadatas"][0][i] or {}
                        })
            
            return memories
        else:
            # 模拟模式：简单的关键词匹配
            # 这里只做演示，实际生产应该用真实的向量搜索
            query_words = set(query.lower().split())
            scored = []
            
            for mem in self._memory_store:
                mem_words = set(mem["text"].lower().split())
                # 简单的Jaccard相似度
                overlap = len(query_words & mem_words)
                if overlap > 0:
                    scored.append({
                        "id": mem["id"],
                        "text": mem["text"],
                        "distance": 1.0 - overlap / max(len(query_words | mem_words), 1),
                        "metadata": mem["metadata"]
                    })
            
            scored.sort(key=lambda x: x["distance"])
            return scored[:top_k]
    
    def chat(self, user_input: str, show_context: bool = True) -> str:
        """
        带记忆的对话（RAG核心方法）
        
        工作流程：
        1. 根据用户输入检索相关记忆
        2. 将记忆注入到System Prompt中作为上下文
        3. 调用LLM生成回答
        
        Args:
            user_input: 用户的问题或对话内容
            show_context: 是否在输出中显示检索到的上下文
        
        Returns:
            LLM的回答文本
        """
        self.message_count += 1
        
        # Step 1: 检索相关记忆
        relevant_memories = self.retrieve(user_input)
        
        # Step 2: 构建增强Prompt
        context_section = ""
        if relevant_memories:
            context_section = "\n\n【相关记忆】\n"
            for i, mem in enumerate(relevant_memories, 1):
                similarity = max(0, (1 - mem["distance"] / 2)) * 100
                context_section += f"{i}. {mem['text']}"
                if mem['metadata']:
                    context_section += f"\n   (标签: {mem['metadata'].get('topic', 'N/A')})"
                context_section += f"\n"
        else:
            context_section = "\n\n【相关记忆】\n(没有找到相关记忆)"
        
        # Step 3: 构建完整的Prompt
        system_prompt = f"""你是一个有帮助的AI助手，名叫{self.name}。
你有访问用户记忆库的能力。当你看到【相关记忆】部分时，
请基于这些记忆回答用户的问题。
如果记忆中没有相关信息，请如实说明'记忆库中没有相关信息'。"""
        
        full_prompt = f"{system_prompt}\n{context_section}\n【用户问题】\n{user_input}"
        
        if show_context:
            print(f"\n📋 检索到 {len(relevant_memories)} 条相关记忆")
            if relevant_memories:
                for i, mem in enumerate(relevant_memories, 1):
                    sim = max(0, (1 - mem['distance']/2)) * 100
                    print(f"   [{i}] (相似度{sim:.0f}%) {mem['text'][:50]}...")
        
        # Step 4: 调用LLM
        if self.use_openai:
            response = self._call_openai(full_prompt)
        else:
            response = self._demo_response(user_input, relevant_memories)
        
        return response
    
    def _call_openai(self, prompt: str) -> str:
        """调用OpenAI API"""
        try:
            import openai
            client = openai.OpenAI(api_key=self.openai_api_key)
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI API调用失败: {e}"
    
    def _demo_response(self, user_input: str, memories: List[Dict]) -> str:
        """
        Demo模式的响应生成（不需要API Key）
        
        在没有API Key时，我们基于检索到的记忆生成一个"模拟"的回答，
        展示RAG的工作原理。
        """
        if not memories:
            return "（Demo模式）记忆库中没有找到与您问题相关的内容。"
        
        # 找到最相似的那条记忆
        best_memory = memories[0]
        similarity = max(0, (1 - best_memory['distance']/2)) * 100
        
        # 基于记忆生成回答
        responses = [
            f"（Demo模式，相似度{similarity:.0f}%）根据我的记忆：{best_memory['text']}",
            f"（Demo模式）我找到了相关的记忆：{best_memory['text']}。这是我目前最相关的记忆记录。",
            f"（Demo模式）检索到{len(memories)}条相关记忆，最匹配的是：{best_memory['text'][:80]}..."
        ]
        
        return responses[self.message_count % len(responses)]
    
    def get_stats(self) -> Dict:
        """获取记忆库的统计信息"""
        if self.use_chromadb:
            count = self.collection.count()
        else:
            count = len(self._memory_store)
        
        return {
            "agent_name": self.name,
            "total_memories": count,
            "total_conversations": self.message_count,
            "top_k": self.top_k,
            "mode": "ChromaDB" if self.use_chromadb else "Memory"
        }
    
    def clear_all_memories(self):
        """清空所有记忆（危险操作！）"""
        if self.use_chromadb:
            try:
                self.client.delete_collection(name="memory_store")
                self.client.create_collection(
                    name="memory_store",
                    metadata={"description": "记忆Agent的记忆库"}
                )
            except:
                pass
        else:
            self._memory_store = []
        print("🗑️  所有记忆已清空")


# ============================================================
# 第三部分：演示RAG完整流程
# ============================================================

def demo_rag_complete_flow():
    """
    演示完整的RAG流程：
    1. 创建MemoryAgent
    2. 添加一批记忆
    3. 进行多次对话，观察检索效果
    """
    print("\n" + "="*60)
    print("🔗 第三部分：RAG完整流程演示")
    print("="*60)
    
    # 创建Agent实例
    agent = MemoryAgent(
        name="小明",
        db_path="./day11_demo_agent",
        top_k=3
    )
    
    # 添加一批初始记忆
    print("\n📝 添加初始记忆...")
    initial_memories = [
        {
            "text": "用户正在学习Python编程，已经掌握了基础语法，正在学习函数和模块",
            "metadata": {"topic": "Python学习", "priority": "high"}
        },
        {
            "text": "用户想开发一个个人博客网站，计划使用Flask框架和SQLite数据库",
            "metadata": {"topic": "项目计划", "priority": "high"}
        },
        {
            "text": "用户对机器学习很感兴趣，特别想了解神经网络和深度学习",
            "metadata": {"topic": "机器学习", "priority": "medium"}
        },
        {
            "text": "用户最喜欢的编程语言是JavaScript，喜欢用Node.js写后端",
            "metadata": {"topic": "编程偏好", "priority": "low"}
        },
        {
            "text": "用户住在上海，在一家互联网公司工作，工作很忙但很有成就感",
            "metadata": {"topic": "生活信息", "priority": "low"}
        },
    ]
    agent.add_memories_batch(initial_memories)
    
    # 进行多轮对话测试
    print("\n" + "-"*40)
    print("开始对话测试...")
    print("-"*40)
    
    test_questions = [
        "我最近在学习什么编程语言？",
        "我想做什么网站项目？",
        "我对AI的哪个方向感兴趣？",
        "我住在哪个城市？"
    ]
    
    for q in test_questions:
        print(f"\n👤 用户: {q}")
        response = agent.chat(q)
        print(f"🤖 Agent: {response}")


# ============================================================
# 第四部分：进阶用法演示
# ============================================================

def demo_advanced_usage():
    """
    演示进阶功能：
    1. 过滤检索（根据metadata）
    2. 距离阈值调整
    3. 记忆更新和删除
    """
    print("\n" + "="*60)
    print("🚀 第四部分：进阶用法演示")
    print("="*60)
    
    agent = MemoryAgent(name="进阶助手", db_path="./day11_advanced", top_k=5)
    
    # 添加不同类型的记忆
    memories = [
        {"text": "Python的pip安装命令", "metadata": {"type": "command", "topic": "Python"}},
        {"text": "Git的基本命令包括git add, git commit, git push", "metadata": {"type": "command", "topic": "Git"}},
        {"text": "Docker容器化技术可以打包应用及其依赖", "metadata": {"type": "concept", "topic": "Docker"}},
        {"text": "RESTful API设计原则：简洁、可扩展、 stateless", "metadata": {"type": "concept", "topic": "API"}},
    ]
    agent.add_memories_batch(memories)
    
    # 测试带过滤的检索（ChromaDB支持，但需要额外配置）
    print("\n🔍 测试检索效果...")
    
    # 普通检索
    results = agent.retrieve("编程命令有哪些")
    print(f"   检索'编程命令'找到 {len(results)} 条记忆")
    
    # 调整阈值：只返回非常相似的
    results_strict = agent.retrieve("Git版本控制", threshold=0.5)
    print(f"   严格模式(阈值0.5)找到 {len(results_strict)} 条记忆")


# ============================================================
# 主程序入口
# ============================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          Day 11: Memory Agent - 向量数据库与RAG             ║
    ║                                                          ║
    ║  本程序演示如何用ChromaDB构建向量记忆系统                  ║
    ║  实现语义搜索和检索增强生成（RAG）                        ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # 运行所有演示
    demo_chromadb_basic()
    demo_rag_complete_flow()
    demo_advanced_usage()
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("""
    关键要点：
    1. ChromaDB 是轻量级向量数据库，安装简单 (pip install chromadb)
    2. add_memory() 添加记忆，retrieve() 检索记忆，chat() RAG对话
    3. 向量搜索 = 语义搜索，能理解词语含义而不是机械匹配
    4. RAG = 检索 + 增强Prompt + 生成，是LLM应用的核心架构
    
    下一节我们将学习 Browser Agent，让Agent能够访问网页！
    """)
