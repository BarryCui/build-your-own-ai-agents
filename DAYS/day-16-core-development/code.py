#!/usr/bin/env python3
"""
Day 16: 项目开发 — 核心功能实现
演示 TDD 开发流程和核心模块实现
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent.parent / "my-project"
sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# 第一部分：数据模型定义
# ============================================================

class Document:
    """文档数据模型"""
    
    def __init__(self, content: str, metadata: dict = None):
        self.content = content
        self.metadata = metadata or {}
        self.id = hash(content) % (10**9)
    
    def __repr__(self):
        return f"<Document(id={self.id}, len={len(self.content)})>"
    
    def __eq__(self, other):
        if not isinstance(other, Document):
            return False
        return self.content == other.content


class Message:
    """对话消息"""
    
    def __init__(self, role: str, content: str):
        if role not in ["user", "assistant", "system"]:
            raise ValueError(f"Invalid role: {role}")
        self.role = role
        self.content = content
        self.timestamp = None  # 简化：省略时间戳
    
    def __repr__(self):
        return f"<Message(role={self.role})>"
    
    def to_dict(self) -> dict:
        return {"role": self.role, "content": self.content}


# ============================================================
# 第二部分：核心服务实现
# ============================================================

class KnowledgeBase:
    """知识库服务"""
    
    def __init__(self):
        self.documents = []
    
    def add_document(self, content: str, metadata: dict = None) -> Document:
        doc = Document(content, metadata)
        self.documents.append(doc)
        return doc
    
    def search(self, query: str, top_k: int = 5) -> list:
        """简单的关键词搜索（实际项目用向量检索）"""
        query_words = set(query.lower().split())
        results = []
        
        for doc in self.documents:
            doc_words = set(doc.content.lower().split())
            # 计算交集
            common = query_words & doc_words
            if common:
                score = len(common) / len(query_words)
                results.append((doc, score))
        
        # 按分数排序
        results.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, score in results[:top_k]]
    
    def count(self) -> int:
        return len(self.documents)


class DialogueManager:
    """对话管理器"""
    
    def __init__(self, max_history: int = 10):
        self.messages = []
        self.max_history = max_history
    
    def add_message(self, role: str, content: str) -> Message:
        msg = Message(role, content)
        self.messages.append(msg)
        
        # 保持历史长度
        if len(self.messages) > self.max_history * 2:
            self.messages = self.messages[-self.max_history * 2:]
        
        return msg
    
    def get_history(self) -> list:
        return [msg.to_dict() for msg in self.messages]
    
    def get_context(self) -> str:
        """获取对话上下文（简化版）"""
        context = []
        for msg in self.messages[-6:]:
            role = "用户" if msg.role == "user" else "助手"
            context.append(f"{role}: {msg.content}")
        return "\n".join(context)
    
    def clear(self):
        self.messages.clear()


class SimpleRAG:
    """简化的 RAG 系统"""
    
    SYSTEM_PROMPT = "你是一个有帮助的助手。请根据提供的上下文回答问题。"
    
    def __init__(self, knowledge_base: KnowledgeBase = None):
        self.kb = knowledge_base or KnowledgeBase()
        self.dialogue_manager = DialogueManager()
    
    def query(self, question: str) -> dict:
        """处理用户问题"""
        # 1. 检索相关文档
        docs = self.kb.search(question, top_k=3)
        
        # 2. 组装上下文
        context_parts = [self.SYSTEM_PROMPT, ""]
        
        if docs:
            context_parts.append("相关知识：")
            for i, doc in enumerate(docs, 1):
                context_parts.append(f"{i}. {doc.content}")
            context_parts.append("")
        
        # 3. 添加对话历史
        context_parts.append("对话历史：")
        context_parts.append(self.dialogue_manager.get_context())
        context_parts.append("")
        context_parts.append(f"用户问题: {question}")
        
        # 4. 保存用户问题
        self.dialogue_manager.add_message("user", question)
        
        # 5. 生成回答（这里用模拟）
        answer = self._generate_answer(question, docs)
        
        # 6. 保存助手回答
        self.dialogue_manager.add_message("assistant", answer)
        
        return {
            "answer": answer,
            "sources": [{"content": doc.content} for doc in docs],
            "num_sources": len(docs)
        }
    
    def _generate_answer(self, question: str, docs: list) -> str:
        """生成回答（模拟 LLM）"""
        if not docs:
            return "抱歉，我在知识库中没有找到相关信息。"
        
        best_doc = docs[0]
        return f"根据我的知识库：{best_doc.content}。如果有其他问题，欢迎继续提问！"


# ============================================================
# 第三部分：TDD 测试用例
# ============================================================

import pytest


class TestDocument:
    """Document 模型测试"""
    
    def test_create_document(self):
        doc = Document("Hello World", {"source": "test"})
        assert doc.content == "Hello World"
        assert doc.metadata["source"] == "test"
        assert doc.id is not None
    
    def test_document_equality(self):
        doc1 = Document("Hello")
        doc2 = Document("Hello")
        doc3 = Document("World")
        assert doc1 == doc2
        assert doc1 != doc3
    
    def test_document_empty_content(self):
        doc = Document("")
        assert doc.content == ""


class TestMessage:
    """Message 模型测试"""
    
    def test_create_user_message(self):
        msg = Message("user", "Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
    
    def test_create_assistant_message(self):
        msg = Message("assistant", "Hi there")
        assert msg.role == "assistant"
    
    def test_create_system_message(self):
        msg = Message("system", "You are helpful")
        assert msg.role == "system"
    
    def test_invalid_role_raises(self):
        with pytest.raises(ValueError):
            Message("invalid_role", "test")
    
    def test_to_dict(self):
        msg = Message("user", "Hello")
        d = msg.to_dict()
        assert d == {"role": "user", "content": "Hello"}


class TestKnowledgeBase:
    """KnowledgeBase 服务测试"""
    
    def test_create_knowledge_base(self):
        kb = KnowledgeBase()
        assert kb.count() == 0
    
    def test_add_document(self):
        kb = KnowledgeBase()
        doc = kb.add_document("Test content")
        assert kb.count() == 1
        assert doc.content == "Test content"
    
    def test_add_multiple_documents(self):
        kb = KnowledgeBase()
        kb.add_document("First")
        kb.add_document("Second")
        assert kb.count() == 2
    
    def test_search_finds_matching(self):
        kb = KnowledgeBase()
        kb.add_document("Python is a programming language")
        kb.add_document("JavaScript is for web development")
        results = kb.search("Python")
        assert len(results) >= 1
        assert "Python" in results[0].content
    
    def test_search_no_match(self):
        kb = KnowledgeBase()
        kb.add_document("Python programming")
        results = kb.search("JavaScript")
        assert len(results) == 0
    
    def test_search_with_metadata(self):
        kb = KnowledgeBase()
        kb.add_document("Test", {"category": "tech"})
        kb.add_document("Hello", {"category": "general"})
        results = kb.search("Test")
        assert len(results) == 1
        assert results[0].metadata["category"] == "tech"


class TestDialogueManager:
    """DialogueManager 服务测试"""
    
    def test_create_dialogue_manager(self):
        dm = DialogueManager()
        assert dm.count == 0
    
    def test_add_message(self):
        dm = DialogueManager()
        dm.add_message("user", "Hello")
        assert len(dm.messages) == 1
    
    def test_add_multiple_messages(self):
        dm = DialogueManager()
        dm.add_message("user", "Hello")
        dm.add_message("assistant", "Hi")
        dm.add_message("user", "How are you?")
        assert len(dm.messages) == 3
    
    def test_get_history(self):
        dm = DialogueManager()
        dm.add_message("user", "Hello")
        dm.add_message("assistant", "Hi")
        history = dm.get_history()
        assert len(history) == 2
        assert history[0]["role"] == "user"
    
    def test_max_history_limit(self):
        dm = DialogueManager(max_history=2)
        for i in range(10):
            dm.add_message("user", f"Message {i}")
        # 应该只保留最近的消息
        assert len(dm.messages) <= 4  # max_history * 2
    
    def test_clear_history(self):
        dm = DialogueManager()
        dm.add_message("user", "Hello")
        dm.clear()
        assert len(dm.messages) == 0


class TestSimpleRAG:
    """SimpleRAG 服务测试"""
    
    def test_create_rag(self):
        rag = SimpleRAG()
        assert rag.kb is not None
        assert rag.dialogue_manager is not None
    
    def test_query_with_knowledge(self):
        kb = KnowledgeBase()
        kb.add_document("地球是圆的")
        
        rag = SimpleRAG(kb)
        result = rag.query("地球是什么形状？")
        
        assert "answer" in result
        assert "sources" in result
        assert len(result["sources"]) >= 1
    
    def test_query_without_knowledge(self):
        kb = KnowledgeBase()
        rag = SimpleRAG(kb)
        result = rag.query("什么是暗物质？")
        
        assert "answer" in result
        assert "不知道" in result["answer"] or "没有找到" in result["answer"]
    
    def test_query_updates_history(self):
        kb = KnowledgeBase()
        rag = SimpleRAG(kb)
        
        rag.query("Hello")
        assert len(rag.dialogue_manager.messages) == 2  # user + assistant


# ============================================================
# 第四部分：主程序入口
# ============================================================

def run_demo():
    """运行演示"""
    print("=" * 60)
    print("🔧 Day 16: 核心功能实现演示")
    print("=" * 60)
    
    # 1. 创建知识库
    print("\n📚 创建知识库...")
    kb = KnowledgeBase()
    kb.add_document("Python 是一种高级编程语言，由 Guido van Rossum 创建。")
    kb.add_document("JavaScript 主要用于网页前端开发，现在也可用于后端(Node.js)。")
    kb.add_document("Java 是一种面向对象的编程语言，广泛用于企业级应用。")
    kb.add_document("Go 是 Google 开发的编译型语言，适合高并发服务。")
    print(f"   知识库包含 {kb.count()} 个文档")
    
    # 2. 测试搜索
    print("\n🔍 测试搜索...")
    results = kb.search("Python")
    print(f"   搜索 'Python' 找到 {len(results)} 个结果")
    
    results = kb.search("网页")
    print(f"   搜索 '网页' 找到 {len(results)} 个结果")
    
    # 3. 创建 RAG 系统
    print("\n🤖 创建 RAG 系统...")
    rag = SimpleRAG(kb)
    
    # 4. 测试对话
    print("\n💬 开始对话...")
    questions = [
        "Python 是什么？",
        "JavaScript 用来做什么？",
        "Go 语言是谁开发的？"
    ]
    
    for q in questions:
        print(f"\n   用户: {q}")
        result = rag.query(q)
        print(f"   助手: {result['answer']}")
        print(f"   来源: {result['num_sources']} 个相关文档")
    
    # 5. 打印对话历史
    print("\n📜 对话历史:")
    for msg in rag.dialogue_manager.get_history():
        role = "用户" if msg["role"] == "user" else "助手"
        print(f"   {role}: {msg['content'][:50]}{'...' if len(msg['content']) > 50 else ''}")


def run_tests():
    """运行测试"""
    print("=" * 60)
    print("🧪 运行 TDD 测试")
    print("=" * 60)
    
    # 使用 pytest
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", __file__, "-v", "--tb=short"],
        capture_output=False
    )
    
    return result.returncode == 0


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Day 16 核心功能实现演示")
    parser.add_argument("--test", action="store_true", help="运行测试")
    parser.add_argument("--demo", action="store_true", help="运行演示")
    
    args = parser.parse_args()
    
    if args.test:
        success = run_tests()
        sys.exit(0 if success else 1)
    else:
        run_demo()
        print("\n" + "=" * 60)
        print("✅ 演示完成！")
        print("=" * 60)
        print("\n提示：")
        print("  python code.py --demo  # 运行演示")
        print("  python code.py --test  # 运行 TDD 测试")
