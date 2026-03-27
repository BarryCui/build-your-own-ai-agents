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
