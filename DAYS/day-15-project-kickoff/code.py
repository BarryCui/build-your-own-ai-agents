#!/usr/bin/env python3
"""
Day 15: 项目脚手架生成器
根据选择的项目类型，自动生成基础代码结构
"""

import os
import sys
from pathlib import Path

# 项目类型定义
PROJECT_TYPES = {
    "1": {
        "name": "智能客服机器人",
        "dir": "customer-service-bot",
        "modules": [
            ("src/__init__.py", """\"\"\"智能客服机器人源码包\"\"\"
__version__ = "0.1.0"
"""),
            ("src/knowledge_base.py", '''"""知识库模块 - 负责文档解析、分块、向量化\"\"\"
from typing import List, Dict, Optional
import hashlib
from datetime import datetime


class Document:
    """文档对象"""
    def __init__(self, content: str, metadata: Dict = None):
        self.id = hashlib.md5(content.encode()).hexdigest()
        self.content = content
        self.metadata = metadata or {}
        self.created_at = datetime.now()
    
    def __repr__(self):
        return f"<Document(id={self.id[:8]}...)>"


class TextSplitter:
    """文本分块器"""
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split(self, text: str) -> List[str]:
        """将长文本分割成小块"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
        return chunks


class KnowledgeBase:
    """知识库主类"""
    def __init__(self, vector_store=None):
        self.documents: List[Document] = []
        self.vector_store = vector_store
        self.text_splitter = TextSplitter()
    
    def add_document(self, content: str, metadata: Dict = None) -> Document:
        """添加文档到知识库"""
        doc = Document(content, metadata)
        self.documents.append(doc)
        
        # 分块并向量化
        chunks = self.text_splitter.split(content)
        if self.vector_store:
            self.vector_store.add_texts(chunks, metadatas=[metadata] * len(chunks))
        
        return doc
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """语义搜索"""
        if not self.vector_store:
            return []
        
        results = self.vector_store.similarity_search_with_score(query, k=top_k)
        return [
            {"content": doc.page_content, "metadata": doc.metadata, "score": score}
            for doc, score in results
        ]
    
    def count(self) -> int:
        """返回文档数量"""
        return len(self.documents)


def create_sample_knowledge_base():
    """创建示例知识库"""
    kb = KnowledgeBase()
    
    sample_docs = [
        ("产品退换货政策：自购买之日起7天内可申请退换货，15天内可申请换货。",
         {"source": "policy", "category": "售后"}),
        ("我们的客服工作时间：工作日9:00-18:00，节假日10:00-17:00。",
         {"source": "policy", "category": "服务时间"}),
        ("如何重置密码：点击登录页的\"忘记密码\"链接，输入注册邮箱，我们会发送重置链接。",
         {"source": "faq", "category": "账户"}),
    ]
    
    for content, metadata in sample_docs:
        kb.add_document(content, metadata)
    
    return kb


if __name__ == "__main__":
    print("=" * 50)
    print("🏗️  智能客服机器人 - 脚手架代码")
    print("=" * 50)
    
    kb = create_sample_knowledge_base()
    print(f"\\n✅ 知识库创建成功！共 {kb.count()} 个文档")
    
    # 测试搜索
    results = kb.search("退换货")
    print(f"\\n🔍 搜索\"退换货\"结果：")
    for i, r in enumerate(results, 1):
        print(f"  {i}. [{r['metadata']['category']}] {r['content'][:50]}...")
'''),
            ("src/dialogue_manager.py", '''"""对话管理模块 - 管理多轮对话上下文\"\"\"
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json


class Message:
    """对话消息"""
    def __init__(self, role: str, content: str):
        self.role = role  # "user" | "assistant" | "system"
        self.content = content
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat()
        }


class DialogueManager:
    """对话管理器"""
    def __init__(self, max_history: int = 10):
        self.messages: List[Message] = []
        self.max_history = max_history
        self.session_id = None
    
    def add_message(self, role: str, content: str) -> Message:
        """添加消息"""
        msg = Message(role, content)
        self.messages.append(msg)
        
        # 保持历史长度
        if len(self.messages) > self.max_history * 2:
            self.messages = self.messages[-self.max_history * 2:]
        
        return msg
    
    def get_history(self) -> List[Dict]:
        """获取对话历史"""
        return [msg.to_dict() for msg in self.messages]
    
    def get_context_for_llm(self) -> List[Dict]:
        """获取适合传给 LLM 的格式"""
        return [
            {"role": msg.role, "content": msg.content}
            for msg in self.messages
        ]
    
    def clear(self):
        """清空对话历史"""
        self.messages.clear()
    
    def summarize_if_too_long(self, llm_callable) -> str:
        """如果对话太长，进行摘要"""
        if len(self.messages) < self.max_history * 2:
            return ""
        
        # 简单实现：保留最近 N 条消息
        summary = f"[对话摘要：共 {len(self.messages)} 条消息]"
        self.messages = self.messages[-self.max_history:]
        self.messages.insert(0, Message("system", summary))
        
        return summary


if __name__ == "__main__":
    dm = DialogueManager(max_history=5)
    
    # 模拟对话
    dm.add_message("user", "我想退换货")
    dm.add_message("assistant", "好的，请问您是在购买后多长时间内？")
    dm.add_message("user", "6天了")
    dm.add_message("assistant", "6天内在7天退换货范围内，请问是什么原因要退换呢？")
    
    print("📝 对话历史：")
    for msg in dm.get_history():
        print(f"  [{msg[\'role\']}] {msg[\'content\']}")
'''),
            ("src/sentiment_analyzer.py", '''"""情感分析模块 - 识别用户情绪\"\"\"
from enum import Enum
from typing import Dict


class Sentiment(Enum):
    """情感枚举"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    ANGRY = "angry"
    HAPPY = "happy"


class SentimentAnalyzer:
    \"\"\"情感分析器（简化版，实际项目中可接入API）\"\"\"
    
    POSITIVE_WORDS = ["好", "谢谢", "棒", "喜欢", "满意", "不错", "太棒了", "优秀"]
    NEGATIVE_WORDS = ["差", "烂", "垃圾", "失望", "不满", "投诉", "愤怒", "太差"]
    ANGRY_WORDS = ["投诉", "举报", "曝光", "退款", "退货", "赔偿", "垃圾", "废物"]
    
    def analyze(self, text: str) -> Dict:
        \"\"\"分析文本情感\"\"\"
        text_lower = text.lower()
        
        positive_count = sum(1 for w in self.POSITIVE_WORDS if w in text)
        negative_count = sum(1 for w in self.NEGATIVE_WORDS if w in text)
        angry_count = sum(1 for w in self.ANGRY_WORDS if w in text)
        
        if angry_count > 0:
            sentiment = Sentiment.ANGRY
            score = -0.9
        elif negative_count > positive_count:
            sentiment = Sentiment.NEGATIVE
            score = -0.6
        elif positive_count > negative_count:
            sentiment = Sentiment.POSITIVE
            score = 0.6
        else:
            sentiment = Sentiment.NEUTRAL
            score = 0.0
        
        return {
            "sentiment": sentiment.value,
            "score": score,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "angry_count": angry_count
        }
    
    def get_response_by_sentiment(self, sentiment: Sentiment) -> str:
        \"\"\"根据情感返回合适的回复\"\"\"
        responses = {
            Sentiment.POSITIVE: "感谢您的好评！请问还有其他问题吗？",
            Sentiment.NEUTRAL: "好的，我已经了解您的问题，让我来帮您处理。",
            Sentiment.NEGATIVE: "很抱歉给您带来不好的体验，我会尽快帮您解决。",
            Sentiment.ANGRY: "我理解您现在很着急，请放心，我们会第一时间处理您的问题。",
            Sentiment.HAPPY: "很高兴能帮助您！请问还有什么需要帮忙的吗？"
        }
        return responses.get(sentiment, responses[Sentiment.NEUTRAL])


if __name__ == "__main__":
    analyzer = SentimentAnalyzer()
    
    test_texts = [
        "这个产品太棒了，我非常满意！",
        "一般般，没什么特别的",
        "太差了，完全不好用",
        "我要投诉你们，太垃圾了！"
    ]
    
    for text in test_texts:
        result = analyzer.analyze(text)
        response = analyzer.get_response_by_sentiment(Sentiment(result["sentiment"]))
        print(f"文本: {text}")
        print(f"情感: {result[\'sentiment\']} (score: {result[\'score\']:.2f})")
        print(f"回复: {response}")
        print()
'''),
            ("src/answer_generator.py", '''"""答案生成模块 - RAG + LLM 生成答案\"\"\"
from typing import List, Dict, Optional
from .knowledge_base import KnowledgeBase
from .dialogue_manager import DialogueManager


class AnswerGenerator:
    \"\"\"答案生成器\"\"\"
    
    SYSTEM_PROMPT = \"\"\"你是一个专业的智能客服。请根据提供的知识库内容回答用户问题。
如果知识库中没有相关信息，请如实告知用户，并建议转人工服务。
回答要专业、友好、有耐心。\"\"\"
    
    def __init__(self, llm_callable=None):
        self.llm_callable = llm_callable
        self.knowledge_base = None
        self.dialogue_manager = DialogueManager()
    
    def set_knowledge_base(self, kb: KnowledgeBase):
        \"\"\"设置知识库\"\"\"
        self.knowledge_base = kb
    
    def generate(
        self,
        query: str,
        use_knowledge_base: bool = True,
        use_dialogue_history: bool = True
    ) -> str:
        \"\"\"生成答案\"\"\"
        context_parts = []
        
        # 1. 添加系统提示
        context_parts.append(f"系统: {self.SYSTEM_PROMPT}")
        
        # 2. 添加对话历史
        if use_dialogue_history and self.dialogue_manager.messages:
            history = self.dialogue_manager.get_context_for_llm()
            for msg in history[-6:]:  # 最近3轮对话
                role = "用户" if msg["role"] == "user" else "客服"
                context_parts.append(f"{role}: {msg[\"content\"]}")
        
        # 3. 添加知识库内容
        if use_knowledge_base and self.knowledge_base:
            results = self.knowledge_base.search(query, top_k=3)
            if results:
                context_parts.append("\\n知识库内容：")
                for i, r in enumerate(results, 1):
                    context_parts.append(
                        f"{i}. [{r[\'metadata\'].get(\'category\', \'unknown\')}] "
                        f"{r[\'content\']}"
                    )
        
        # 4. 添加当前问题
        context_parts.append(f"用户: {query}")
        
        full_prompt = "\\n".join(context_parts)
        
        # 调用 LLM（这里用模拟）
        if self.llm_callable:
            response = self.llm_callable(full_prompt)
        else:
            # 简单模拟
            response = self._mock_generate(query, results if use_knowledge_base else [])
        
        # 保存对话历史
        self.dialogue_manager.add_message("user", query)
        self.dialogue_manager.add_message("assistant", response)
        
        return response
    
    def _mock_generate(self, query: str, search_results: List[Dict]) -> str:
        \"\"\"模拟生成答案（实际项目中替换为真实 LLM 调用）\"\"\"
        if search_results:
            best_result = search_results[0]
            return f"根据我们的信息：{best_result[\'content\']}"
        return "抱歉，我没有找到相关信息，建议您联系人工客服获取帮助。"
    
    def reset(self):
        \"\"\"重置对话状态\"\"\"
        self.dialogue_manager.clear()


if __name__ == "__main__":
    from .knowledge_base import create_sample_knowledge_base
    
    # 初始化
    generator = AnswerGenerator()
    kb = create_sample_knowledge_base()
    generator.set_knowledge_base(kb)
    
    # 测试对话
    print("=" * 50)
    print("🤖 智能客服机器人演示")
    print("=" * 50)
    
    queries = [
        "我想退换货可以吗？",
        "那是七天以内都可以吗？",
        "好的谢谢"
    ]
    
    for query in queries:
        print(f"\\n👤 用户: {query}")
        response = generator.generate(query)
        print(f"🤖 客服: {response}")
'''),
            ("api/main.py", '''"""FastAPI 主入口\"\"\"
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="智能客服 API", version="1.0.0")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    \"\"\"聊天请求\"\"\"
    message: str
    session_id: Optional[str] = None
    use_knowledge_base: bool = True


class ChatResponse(BaseModel):
    \"\"\"聊天响应\"\"\"
    answer: str
    sources: Optional[List[dict]] = None
    sentiment: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "智能客服 API 运行中", "version": "1.0.0"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    \"\"\"聊天接口\"\"\"
    # TODO: 接入真实的 Generator
    return ChatResponse(
        answer=f"收到消息: {request.message}",
        sources=[],
        sentiment="neutral"
    )


@app.post("/reset")
async def reset_session(session_id: str):
    \"\"\"重置会话\"\"\"
    return {"message": f"会话 {session_id} 已重置"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''),
            ("requirements.txt", """fastapi==0.109.0
uvicorn==0.27.0
pydantic==2.5.0
openai==1.12.0
langchain==0.1.4
chromadb==0.4.22
faiss-cpu==1.7.4
python-multipart==0.0.6
"""),
            (".env.example", """# API Keys
OPENAI_API_KEY=your-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1

# 服务配置
API_PORT=8000
LOG_LEVEL=INFO
"""),
            ("README.md", """# 智能客服机器人

基于 RAG 的智能客服系统，支持多轮对话、知识库检索、情感分析。

## 功能特性

- 🤖 多轮对话管理
- 📚 RAG 知识库检索
- 💭 情感分析
- 🔄 上下文理解

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入 API Key

# 运行服务
python api/main.py
```

## 项目结构

```
├── src/
│   ├── knowledge_base.py    # 知识库模块
│   ├── dialogue_manager.py  # 对话管理
│   ├── sentiment_analyzer.py # 情感分析
│   └── answer_generator.py  # 答案生成
├── api/
│   └── main.py              # FastAPI 服务
└── requirements.txt
```

## 许可证

MIT
"""),
        ]
    },
    "2": {
        "name": "自动化研究助手",
        "dir": "research-assistant",
        "modules": [
            ("src/__init__.py", """\"\"\"自动化研究助手源码包\"\"\"
__version__ = "0.1.0"
"""),
            ("src/searcher.py", '''"""多源搜索模块\"\"\"
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import asyncio


class SearchSource(Enum):
    \"\"\"搜索来源枚举\"\"\"
    GOOGLE = "google"
    ARXIV = "arxiv"
    WIKIPEDIA = "wikipedia"
    NEWS = "news"


@dataclass
class SearchResult:
    \"\"\"搜索结果\"\"\"
    title: str
    url: str
    snippet: str
    source: SearchSource
    published_date: Optional[str] = None


class BaseSearcher:
    \"\"\"搜索器基类\"\"\"
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
    
    async def search(self, query: str, num_results: int = 10) -> List[SearchResult]:
        \"\"\"搜索接口\"\"\"
        raise NotImplementedError


class GoogleSearcher(BaseSearcher):
    \"\"\"Google 搜索\"\"\"
    async def search(self, query: str, num_results: int = 10) -> List[SearchResult]:
        # 实际项目中接入 SerpAPI 或 Google Custom Search API
        await asyncio.sleep(0.1)  # 模拟
        return [
            SearchResult(
                title=f"Google Result for {query}",
                url="https://example.com",
                snippet="这是一条模拟的搜索结果...",
                source=SearchSource.GOOGLE
            )
        ]


class ArxivSearcher(BaseSearcher):
    \"\"\"ArXiv 学术搜索\"\"\"
    ARXIV_API = "http://export.arxiv.org/api/query"
    
    async def search(self, query: str, num_results: int = 10) -> List[SearchResult]:
        import aiohttp
        results = []
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{self.ARXIV_API}?search_query=all:{query}&max_results={num_results}"
                async with session.get(url) as resp:
                    text = await resp.text()
                    # 解析 XML（简化）
                    results = self._parse_arxiv_response(text)
        except Exception as e:
            results = [SearchResult(
                title=f"ArXiv Paper: {query}",
                url="https://arxiv.org",
                snippet="学术论文搜索结果...",
                source=SearchSource.ARXIV
            )]
        return results[:num_results]
    
    def _parse_arxiv_response(self, xml_text: str) -> List[SearchResult]:
        # 简化解析
        return []


class MultiSourceSearcher:
    \"\"\"多源搜索聚合器\"\"\"
    def __init__(self):
        self.searchers = {
            SearchSource.GOOGLE: GoogleSearcher(),
            SearchSource.ARXIV: ArxivSearcher(),
        }
    
    async def search_all(self, query: str, sources: List[SearchSource] = None) -> Dict[SearchSource, List[SearchResult]]:
        \"\"\"并发搜索多个来源\"\"\"
        if sources is None:
            sources = list(self.searchers.keys())
        
        tasks = {}
        for source in sources:
            if source in self.searchers:
                tasks[source] = self.searchers[source].search(query)
        
        results = {}
        completed = await asyncio.gather(*tasks.values(), return_exceptions=True)
        
        for source, result in zip(tasks.keys(), completed):
            if isinstance(result, Exception):
                results[source] = []
            else:
                results[source] = result
        
        return results


if __name__ == "__main__":
    async def test():
        searcher = MultiSourceSearcher()
        results = await searcher.search_all("machine learning")
        for source, items in results.items():
            print(f"\\n{source.value}:")
            for item in items[:2]:
                print(f"  - {item.title}")
    
    asyncio.run(test())
'''),
            ("src/summarizer.py", '''"""摘要生成模块\"\"\"
from typing import List, Dict
from dataclasses import dataclass


@dataclass
class Summary:
    \"\"\"摘要对象\"\"\"
    original_length: int
    summary_length: int
    key_points: List[str]
    full_summary: str


class Summarizer:
    \"\"\"文本摘要器（简化版）\"\"\"
    
    def summarize(self, text: str, max_length: int = 500) -> Summary:
        \"\"\"生成摘要\"\"\"
        # 简化实现：取前 N 个字符 + 提取关键句
        sentences = text.split("。")
        key_points = [s.strip() for s in sentences[:5] if s.strip()]
        
        summary = text[:max_length] + "..." if len(text) > max_length else text
        
        return Summary(
            original_length=len(text),
            summary_length=len(summary),
            key_points=key_points,
            full_summary=summary
        )
    
    def extract_facts(self, text: str) -> List[str]:
        \"\"\"提取关键事实\"\"\"
        # 简化实现
        facts = []
        lines = text.split("\\n")
        for line in lines[:10]:
            if len(line) > 20:
                facts.append(line.strip())
        return facts


if __name__ == "__main__":
    sample_text = \"\"\"
人工智能（AI）是计算机科学的一个分支，致力于开发能够执行通常需要人类智能的任务的系统。
这包括视觉感知、语音识别、决策制定和语言翻译等。机器学习是人工智能的一个子集，
它使用统计技术使计算机系统能够从数据中"学习"，而无需明确编程。深度学习是机器学习的一个分支，
它使用多层神经网络来分析各种因素的数据。
    \"\"\"
    
    summarizer = Summarizer()
    summary = summarizer.summarize(sample_text)
    
    print("📝 摘要结果：")
    print(f"原文长度: {summary.original_length}")
    print(f"摘要长度: {summary.summary_length}")
    print(f"关键点: {summary.key_points}")
    print(f"摘要内容: {summary.full_summary}")
'''),
            ("src/report_generator.py", '''"""报告生成模块\"\"\"
from typing import List, Dict
from datetime import datetime
from dataclasses import dataclass


@dataclass
class ReportSection:
    \"\"\"报告章节\"\"\"
    title: str
    content: str
    level: int = 1  # 1=一级标题, 2=二级标题


class ReportGenerator:
    \"\"\"报告生成器\"\"\"
    
    def __init__(self, title: str):
        self.title = title
        self.sections: List[ReportSection] = []
        self.metadata = {
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "author": "Research Assistant AI"
        }
    
    def add_section(self, title: str, content: str, level: int = 2):
        \"\"\"添加章节\"\"\"
        self.sections.append(ReportSection(title, content, level))
    
    def add_executive_summary(self, summary: str):
        \"\"\"添加执行摘要\"\"\"
        self.add_section("执行摘要", summary, level=1)
    
    def add_introduction(self, intro: str):
        \"\"\"添加引言\"\"\"
        self.add_section("引言", intro)
    
    def add_conclusion(self, conclusion: str):
        \"\"\"添加结论\"\"\"
        self.add_section("结论", conclusion)
    
    def generate_markdown(self) -> str:
        \"\"\"生成 Markdown 格式报告\"\"\"
        lines = []
        
        # 标题
        lines.append(f"# {self.title}")
        lines.append("")
        lines.append(f"**生成时间**: {self.metadata[\'created_at\']}")
        lines.append(f"**作者**: {self.metadata[\'author\']}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # 章节
        for section in self.sections:
            if section.level == 1:
                lines.append(f"## {section.title}")
            else:
                lines.append(f"### {section.title}")
            lines.append("")
            lines.append(section.content)
            lines.append("")
        
        return "\\n".join(lines)
    
    def generate_html(self) -> str:
        \"\"\"生成 HTML 格式报告\"\"\"
        md = self.generate_markdown()
        # 简化：直接包装
        return f\"\"\"
<!DOCTYPE html>
<html>
<head>
    <title>{self.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #333; }}
        h2 {{ color: #666; }}
        pre {{ background: #f5f5f5; padding: 10px; overflow-x: auto; }}
    </style>
</head>
<body>
    <pre>{md}</pre>
</body>
</html>
\"\"\"
    
    def save(self, filename: str, format: str = "md"):
        \"\"\"保存报告到文件\"\"\"
        if format == "md":
            content = self.generate_markdown()
        else:
            content = self.generate_html()
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        
        return filename


if __name__ == "__main__":
    # 生成示例报告
    report = ReportGenerator("AI Agent 研究报告")
    
    report.add_executive_summary(
        "本报告研究了 AI Agent 的最新发展，包括技术架构、"
        "应用场景和未来趋势。"
    )
    
    report.add_introduction(
        "AI Agent 是人工智能领域的重要研究方向，旨在构建能够自主"
        "感知、决策和执行任务的智能系统。"
    )
    
    report.add_section("技术架构", "AI Agent 通常包含感知、推理、决策和执行模块...")
    report.add_section("应用场景", "1. 智能客服\\n2. 自动驾驶\\n3. 机器人控制")
    
    report.add_conclusion(
        "AI Agent 技术正在快速发展，未来将在更多领域发挥重要作用。"
    )
    
    print(report.generate_markdown())
'''),
            ("requirements.txt", """aiohttp==3.9.1
beautifulsoup4==4.12.2
requests==2.31.0
openai==1.12.0
langchain==0.1.4
python-docx==1.1.0
markdown==3.5.1
"""),
            ("README.md", """# 自动化研究助手

多源搜索 + 摘要 + 报告生成的 AI 研究工具。

## 功能特性

- 🔍 多源搜索（Google、ArXiv、Wikipedia）
- 📝 智能摘要
- 📊 报告生成

## 快速开始

```bash
pip install -r requirements.txt
python -m src.searcher
```
"""),
        ]
    },
    "3": {
        "name": "代码审查 Agent",
        "dir": "code-review-agent",
        "modules": [
            ("src/__init__.py", """\"\"\"代码审查 Agent 源码包\"\"\"
__version__ = "0.1.0"
"""),
            ("src/github_client.py", '''"""GitHub API 客户端\"\"\"
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime
import base64


@dataclass
class PullRequest:
    \"\"\"Pull Request 对象\"\"\"
    number: int
    title: str
    body: str
    author: str
    state: str
    diff_url: str
    created_at: str
    labels: List[str]


@dataclass
class CodeFile:
    \"\"\"代码文件\"\"\"
    filename: str
    status: str  # added, modified, deleted
    additions: int
    deletions: int
    content: str


class GitHubClient:
    \"\"\"GitHub API 客户端\"\"\"
    
    def __init__(self, token: str, owner: str, repo: str):
        self.token = token
        self.owner = owner
        self.repo = repo
        self.api_base = "https://api.github.com"
    
    def get_pull_request(self, pr_number: int) -> PullRequest:
        \"\"\"获取 PR 信息\"\"\"
        # 实际项目中使用 requests 调用 GitHub API
        return PullRequest(
            number=pr_number,
            title=f"PR #{pr_number}",
            body="PR 描述",
            author="contributor",
            state="open",
            diff_url=f"https://github.com/{self.owner}/{self.repo}/pull/{pr_number}.diff",
            created_at=datetime.now().isoformat(),
            labels=["feature"]
        )
    
    def get_pr_files(self, pr_number: int) -> List[CodeFile]:
        \"\"\"获取 PR 修改的文件\"\"\"
        return [
            CodeFile(
                filename="src/main.py",
                status="modified",
                additions=50,
                deletions=10,
                content="print(\\"Hello World\\")"
            )
        ]
    
    def get_file_content(self, path: str, ref: str = "main") -> str:
        \"\"\"获取文件内容\"\"\"
        # 实际项目中调用 GitHub API
        return "file content here"


class PRAnalyzer:
    \"\"\"PR 分析器\"\"\"
    
    def __init__(self, github_client: GitHubClient):
        self.github_client = github_client
    
    def analyze_pr(self, pr_number: int) -> Dict:
        \"\"\"分析 PR\"\"\"
        pr = self.github_client.get_pull_request(pr_number)
        files = self.github_client.get_pr_files(pr_number)
        
        return {
            "pr": pr,
            "files": files,
            "stats": {
                "total_files": len(files),
                "total_additions": sum(f.additions for f in files),
                "total_deletions": sum(f.deletions for f in files)
            }
        }


if __name__ == "__main__":
    client = GitHubClient(
        token="dummy-token",
        owner="example",
        repo="project"
    )
    
    analyzer = PRAnalyzer(client)
    result = analyzer.analyze_pr(123)
    
    print(f"PR #{result[\'pr\'].number}: {result[\'pr\'].title}")
    print(f"修改文件数: {result[\'stats\'][\'total_files\']}")
    print(f"新增行数: {result[\'stats\'][\\'total_additions\']}")
    print(f"删除行数: {result[\'stats\'][\\'total_deletions\']}")
'''),
            ("src/bug_detector.py", '''"""Bug 检测模块\"\"\"
from typing import List, Dict, Tuple
from dataclasses import dataclass
from enum import Enum


class BugSeverity(Enum):
    \"\"\"Bug 严重程度\"\"\"
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class BugType(Enum):
    \"\"\"Bug 类型\"\"\"
    SYNTAX = "syntax"
    LOGIC = "logic"
    SECURITY = "security"
    PERFORMANCE = "performance"
    STYLE = "style"


@dataclass
class Bug:
    \"\"\"Bug 对象\"\"\"
    line: int
    column: int
    severity: BugSeverity
    bug_type: BugType
    message: str
    suggestion: str


class SimpleBugDetector:
    \"\"\"简单 Bug 检测器（基于规则）\"\"\"
    
    PATTERNS = [
        # (pattern, severity, bug_type, message, suggestion)
        (
            "eval(",
            BugSeverity.HIGH,
            BugType.SECURITY,
            "使用 eval() 可能导致安全风险",
            "考虑使用 ast.literal_eval() 或重新设计"
        ),
        (
            "print(",
            BugSeverity.INFO,
            BugType.STYLE,
            "调试用的 print 语句",
            "移除或使用日志框架"
        ),
        (
            "except:",
            BugSeverity.MEDIUM,
            BugType.LOGIC,
            "裸 except 子句捕获所有异常",
            "明确指定要捕获的异常类型"
        ),
        (
            "TODO",
            BugSeverity.INFO,
            BugType.STYLE,
            "存在未完成的 TODO 注释",
            "尽快完成或创建 Issue"
        ),
    ]
    
    def detect(self, code: str, filename: str = "file.py") -> List[Bug]:
        \"\"\"检测代码中的 Bug\"\"\"
        bugs = []
        lines = code.split("\\n")
        
        for line_num, line in enumerate(lines, 1):
            for pattern, severity, bug_type, message, suggestion in self.PATTERNS:
                if pattern in line:
                    bugs.append(Bug(
                        line=line_num,
                        column=0,
                        severity=severity,
                        bug_type=bug_type,
                        message=f"{filename}:{line_num} - {message}",
                        suggestion=suggestion
                    ))
        
        return bugs
    
    def check_code_quality(self, code: str) -> Dict:
        \"\"\"代码质量检查\"\"\"
        bugs = self.detect(code)
        
        return {
            "total_issues": len(bugs),
            "by_severity": {
                "critical": len([b for b in bugs if b.severity == BugSeverity.CRITICAL]),
                "high": len([b for b in bugs if b.severity == BugSeverity.HIGH]),
                "medium": len([b for b in bugs if b.severity == BugSeverity.MEDIUM]),
                "low": len([b for b in bugs if b.severity == BugSeverity.LOW]),
                "info": len([b for b in bugs if b.severity == BugSeverity.INFO]),
            },
            "bugs": bugs
        }


if __name__ == "__main__":
    sample_code = """
def process_data(user_input):
    try:
        result = eval(user_input)
        print(result)
    except:
        pass
    # TODO: 添加输入验证
    return result
"""
    
    detector = SimpleBugDetector()
    result = detector.check_code_quality(sample_code)
    
    print(f"发现 {result[\'total_issues\']} 个问题")
    print(f"按严重性: {result[\'by_severity\']}")
    print("\\n详细问题：")
    for bug in result[\'bugs\']:
        print(f"  [{bug.severity.value}] {bug.message}")
        print(f"    建议: {bug.suggestion}")
'''),
            ("src/reviewer.py", '''"""代码审查主模块\"\"\"
from typing import Dict, List
from .bug_detector import SimpleBugDetector, BugSeverity
from .github_client import GitHubClient, PRAnalyzer


class CodeReviewer:
    \"\"\"代码审查主类\"\"\"
    
    def __init__(self, github_token: str = None):
        self.github_client = GitHubClient(
            token=github_token or "dummy",
            owner="example",
            repo="project"
        ) if github_token else None
        self.analyzer = PRAnalyzer(self.github_client) if self.github_client else None
        self.bug_detector = SimpleBugDetector()
    
    def review_code(self, code: str, language: str = "python") -> Dict:
        \"\"\"审查代码\"\"\"
        # Bug 检测
        bug_result = self.bug_detector.check_code_quality(code)
        
        # 生成建议
        suggestions = self._generate_suggestions(bug_result)
        
        return {
            "summary": self._generate_summary(bug_result),
            "issues": bug_result[\'bugs\'],
            "suggestions": suggestions,
            "score": self._calculate_score(bug_result)
        }
    
    def review_pr(self, pr_number: int) -> Dict:
        \"\"\"审查 PR\"\"\"
        if not self.analyzer:
            return {"error": "GitHub client not configured"}
        
        pr_analysis = self.analyzer.analyze_pr(pr_number)
        code_files = pr_analysis[\'files\']
        
        all_issues = []
        for file in code_files:
            if file.status != "deleted":
                issues = self.bug_detector.detect(file.content, file.filename)
                all_issues.extend(issues)
        
        return {
            "pr": pr_analysis[\'pr\'],
            "files_reviewed": len(code_files),
            "total_issues": len(all_issues),
            "issues_by_file": {
                f.filename: self.bug_detector.check_code_quality(f.content)
                for f in code_files if f.status != "deleted"
            }
        }
    
    def _generate_summary(self, bug_result: Dict) -> str:
        \"\"\"生成审查摘要\"\"\"
        total = bug_result[\'total_issues\']
        critical = bug_result[\'by_severity\'][\'critical\']
        high = bug_result[\'by_severity\'][\'high\']
        
        if critical > 0:
            return f"⚠️ 发现 {critical} 个严重问题，需要立即修复"
        elif high > 0:
            return f"🔴 发现 {high} 个高风险问题，建议修复后再合并"
        elif total > 0:
            return f"🟡 发现 {total} 个问题，建议关注"
        else:
            return "✅ 代码审查通过，未发现问题"
    
    def _generate_suggestions(self, bug_result: Dict) -> List[str]:
        \"\"\"生成改进建议\"\"\"
        suggestions = []
        for bug in bug_result[\'bugs\']:
            if bug.suggestion:
                suggestions.append(f"第 {bug.line} 行: {bug.suggestion}")
        return suggestions[:5]  # 最多5条建议
    
    def _calculate_score(self, bug_result: Dict) -> int:
        \"\"\"计算代码评分（0-100）\"\"\"
        base_score = 100
        penalties = {
            BugSeverity.CRITICAL: 20,
            BugSeverity.HIGH: 10,
            BugSeverity.MEDIUM: 5,
            BugSeverity.LOW: 2,
            BugSeverity.INFO: 1,
        }
        
        for bug in bug_result[\'bugs\']:
            base_score -= penalties.get(bug.severity, 1)
        
        return max(0, base_score)


if __name__ == "__main__":
    reviewer = CodeReviewer()
    
    sample_code = """
import os
def bad_function(data):
    result = eval(data)
    print(result)
    except:
        pass
"""
    
    result = reviewer.review_code(sample_code)
    
    print("=" * 50)
    print("🔍 代码审查报告")
    print("=" * 50)
    print(f"\\n📊 评分: {result[\'score\']}/100")
    print(f"\\n📝 {result[\'summary\"]}")
    print(f"\\n💡 建议:")
    for suggestion in result[\'suggestions\']:
        print(f"  - {suggestion}")
'''),
            ("requirements.txt", """requests==2.31.0
PyGithub==2.1.1
openai==1.12.0
langchain==0.1.4
pygments==2.17.2
"""),
            ("README.md", """# 代码审查 Agent

自动分析 GitHub PR，检测 Bug 和代码问题。

## 功能特性

- 🔍 PR 自动拉取
- 🐛 Bug 智能检测
- 💡 优化建议生成
- 📊 代码评分

## 快速开始

```bash
pip install -r requirements.txt
GITHUB_TOKEN=xxx python -m src.reviewer
```
"""),
        ]
    },
    "4": {
        "name": "个人日程管家",
        "dir": "personal-schedule-assistant",
        "modules": [
            ("src/__init__.py", """\"\"\"个人日程管家源码包\"\"\"
__version__ = "0.1.0"
"""),
            ("src/nlu.py", '''"""自然语言理解模块\"\"\"
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


class Intent(Enum):
    \"\"\"意图枚举\"\"\"
    ADD_EVENT = "add_event"
    QUERY_EVENT = "query_event"
    DELETE_EVENT = "delete_event"
    UPDATE_EVENT = "update_event"
    GET_SCHEDULE = "get_schedule"
    SET_REMINDER = "set_reminder"
    UNKNOWN = "unknown"


@dataclass
class ParsedIntent:
    \"\"\"解析后的意图\"\"\"
    intent: Intent
    entities: Dict
    confidence: float
    raw_text: str


class NLUParser:
    \"\"\"自然语言解析器\"\"\"
    
    TIME_PATTERNS = {
        "今天": lambda: datetime.now(),
        "明天": lambda: datetime.now() + timedelta(days=1),
        "后天": lambda: datetime.now() + timedelta(days=2),
        "下周一": lambda: datetime.now() + timedelta(days=(7 - datetime.now().weekday())),
        "周五": lambda: datetime.now() + timedelta(days=(4 - datetime.now().weekday())),
    }
    
    TIME_RE = re.compile(
        r\'(\\d{1,2})[点时](\\d{0,2}分?)?|'
        r\'(今天|明天|后天|这周|下周|下周一|周一|周二|周三|周四|周五|周六|周日)|'
        r\'(\\d{1,2})/(\\d{1,2})|'
        r\'(\\d{4})-(\\d{1,2})-(\\d{1,2})\'
    )
    
    DURATION_RE = re.compile(r\'(\\d+)(分钟|小时|天|周)\')
    
    def parse(self, text: str) -> ParsedIntent:
        \"\"\"解析用户输入\"\"\"
        text = text.strip()
        
        # 意图识别
        intent = self._recognize_intent(text)
        
        # 实体提取
        entities = {}
        entities["time"] = self._extract_time(text)
        entities["duration"] = self._extract_duration(text)
        entities["title"] = self._extract_title(text)
        
        return ParsedIntent(
            intent=intent,
            entities=entities,
            confidence=0.8 if intent != Intent.UNKNOWN else 0.3,
            raw_text=text
        )
    
    def _recognize_intent(self, text: str) -> Intent:
        \"\"\"识别意图\"\"\"
        text_lower = text.lower()
        
        add_keywords = ["添加", "创建", "安排", "新建", "加一个", "提醒我"]
        query_keywords = ["查", "看看", "有什么", "日程", "安排"]
        delete_keywords = ["删除", "取消", "去掉", "不要"]
        update_keywords = ["修改", "改", "更新", "调整"]
        
        for kw in add_keywords:
            if kw in text:
                return Intent.ADD_EVENT
        
        for kw in query_keywords:
            if kw in text:
                return Intent.QUERY_EVENT
        
        for kw in delete_keywords:
            if kw in text:
                return Intent.DELETE_EVENT
        
        for kw in update_keywords:
            if kw in text:
                return Intent.UPDATE_EVENT
        
        return Intent.UNKNOWN
    
    def _extract_time(self, text: str) -> Optional[datetime]:
        \"\"\"提取时间\"\"\"
        for keyword, get_time in self.TIME_PATTERNS.items():
            if keyword in text:
                return get_time()
        
        match = self.TIME_RE.search(text)
        if match:
            # 简化处理
            if match.group(1):
                hour = int(match.group(1))
                minute = int(match.group(2) or "0")
                return datetime.now().replace(hour=hour, minute=minute)
        
        return None
    
    def _extract_duration(self, text: str) -> Optional[int]:
        \"\"\"提取时长（分钟）\"\"\"
        match = self.DURATION_RE.search(text)
        if match:
            value = int(match.group(1))
            unit = match.group(2)
            multipliers = {"分钟": 1, "小时": 60, "天": 1440, "周": 10080}
            return value * multipliers.get(unit, 1)
        return None
    
    def _extract_title(self, text: str) -> str:
        \"\"\"提取标题\"\"\"
        # 移除时间相关的词
        title = text
        for pattern in [self.TIME_RE, self.DURATION_RE]:
            title = pattern.sub("", title)
        
        # 清理
        title = re.sub(r\'[请帮我安排提醒]', \'\', title)
        title = re.sub(r\'\\s+\', \' \', title).strip()
        
        return title or "未命名事件"


class Event:
    \"\"\"日程事件\"\"\"
    def __init__(self, title: str, start_time: datetime, duration: int = 60, description: str = ""):
        self.id = hash(title + start_time.isoformat())
        self.title = title
        self.start_time = start_time
        self.end_time = start_time + timedelta(minutes=duration)
        self.duration = duration
        self.description = description
    
    def __repr__(self):
        return f"<Event({self.title}, {self.start_time.strftime(\'%m-%d %H:%M\')})>"


if __name__ == "__main__":
    parser = NLUParser()
    
    test_inputs = [
        "明天上午10点提醒我开会",
        "后天晚上8点有瑜伽课",
        "查看明天的日程安排",
        "取消明天的会议",
        "下周一上午9点团队周会"
    ]
    
    print("=" * 50)
    print("🗣️ NLU 解析测试")
    print("=" * 50)
    
    for text in test_inputs:
        result = parser.parse(text)
        print(f"\\n输入: {text}")
        print(f"意图: {result.intent.value}")
        print(f"实体: {result.entities}")
        print(f"置信度: {result.confidence}")
'''),
            ("src/memory.py", '''"""长期记忆模块\"\"\"
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, field
import json


@dataclass
class Memory:
    \"\"\"记忆对象\"\"\"
    id: str
    content: str
    memory_type: str  # preference, habit, fact, history
    created_at: datetime
    access_count: int = 0
    last_accessed: datetime = None
    importance: float = 1.0  # 0-1
    
    def access(self):
        \"\"\"访问记忆\"\"\"
        self.access_count += 1
        self.last_accessed = datetime.now()


class LongTermMemory:
    \"\"\"长期记忆系统\"\"\"
    
    def __init__(self):
        self.memories: Dict[str, Memory] = {}
        self._init_default_preferences()
    
    def _init_default_preferences(self):
        \"\"\"初始化默认偏好\"\"\"
        self.add(
            "preferred_meeting_duration",
            "默认会议时长为1小时",
            "preference",
            importance=0.8
        )
        self.add(
            "working_hours",
            "工作时间为工作日9:00-18:00",
            "preference",
            importance=0.9
        )
    
    def add(
        self,
        key: str,
        content: str,
        memory_type: str = "fact",
        importance: float = 1.0
    ) -> Memory:
        \"\"\"添加记忆\"\"\"
        memory = Memory(
            id=key,
            content=content,
            memory_type=memory_type,
            created_at=datetime.now(),
            importance=importance
        )
        self.memories[key] = memory
        return memory
    
    def get(self, key: str) -> Optional[Memory]:
        \"\"\"获取记忆\"\"\"
        if key in self.memories:
            self.memories[key].access()
            return self.memories[key]
        return None
    
    def search(self, query: str, limit: int = 5) -> List[Memory]:
        \"\"\"搜索记忆\"\"\"
        results = []
        query_lower = query.lower()
        
        for memory in self.memories.values():
            if query_lower in memory.content.lower():
                results.append(memory)
        
        # 按重要性和访问次数排序
        results.sort(
            key=lambda m: (m.importance * 0.5 + m.access_count * 0.1),
            reverse=True
        )
        
        return results[:limit]
    
    def get_preferences(self) -> List[Memory]:
        \"\"\"获取所有偏好\"\"\"
        return [m for m in self.memories.values() if m.memory_type == "preference"]
    
    def get_context(self, query: str = None) -> str:
        \"\"\"获取上下文（用于填充 LLM 提示）\"\"\"
        context_parts = ["[用户偏好记忆]"]
        
        for pref in self.get_preferences():
            context_parts.append(f"- {pref.content}")
        
        if query:
            relevant = self.search(query)
            if relevant:
                context_parts.append("\\n[相关记忆]")
                for mem in relevant[:3]:
                    context_parts.append(f"- {mem.content}")
        
        return "\\n".join(context_parts)
    
    def remember_interaction(self, user_input: str, assistant_response: str):
        \"\"\"记住一次交互\"\"\"
        key = f"interaction_{datetime.now().strftime(\'%Y%m%d_%H%M%S\')}"
        content = f"用户: {user_input} | 助手: {assistant_response}"
        self.add(key, content, "history", importance=0.5)
    
    def save(self, filepath: str = "memory.json"):
        \"\"\"保存记忆到文件\"\"\"
        data = {
            key: {
                "content": mem.content,
                "memory_type": mem.memory_type,
                "created_at": mem.created_at.isoformat(),
                "access_count": mem.access_count,
                "importance": mem.importance
            }
            for key, mem in self.memories.items()
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load(self, filepath: str = "memory.json"):
        \"\"\"从文件加载记忆\"\"\"
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            for key, mem_data in data.items():
                self.memories[key] = Memory(
                    id=key,
                    content=mem_data["content"],
                    memory_type=mem_data["memory_type"],
                    created_at=datetime.fromisoformat(mem_data["created_at"]),
                    access_count=mem_data.get("access_count", 0),
                    importance=mem_data.get("importance", 1.0)
                )
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    memory = LongTermMemory()
    
    # 添加记忆
    memory.add("favorite_coffee", "喜欢美式咖啡，不加糖", "preference", importance=0.7)
    memory.add("allergic_to", "对海鲜过敏", "fact", importance=0.9)
    
    # 搜索记忆
    print("🔍 搜索'咖啡':")
    results = memory.search("咖啡")
    for r in results:
        print(f"  - {r.content}")
    
    # 获取上下文
    print("\\n📝 上下文:")
    print(memory.get_context("咖啡"))
'''),
            ("src/scheduler.py", '''"""日程管理模块\"\"\"
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from .nlu import NLUParser, Intent, Event
from .memory import LongTermMemory


@dataclass
class ScheduleResponse:
    \"\"\"日程响应\"\"\"
    success: bool
    message: str
    data: any = None


class ScheduleManager:
    \"\"\"日程管理器\"\"\"
    
    def __init__(self):
        self.events: List[Event] = []
        self.nlu = NLUParser()
        self.memory = LongTermMemory()
    
    def process(self, user_input: str) -> ScheduleResponse:
        \"\"\"处理用户输入\"\"\"
        parsed = self.nlu.parse(user_input)
        
        if parsed.intent == Intent.ADD_EVENT:
            return self._add_event(parsed)
        elif parsed.intent == Intent.QUERY_EVENT:
            return self._query_events(parsed)
        elif parsed.intent == Intent.DELETE_EVENT:
            return self._delete_event(parsed)
        elif parsed.intent == Intent.GET_SCHEDULE:
            return self._get_schedule(parsed)
        else:
            return ScheduleResponse(
                success=False,
                message=f"抱歉，我不太理解您的意思。您可以：\\n"
                        f"- 说「明天上午10点开会」来添加日程\\n"
                        f"- 说「查看明天的安排」来查询日程"
            )
    
    def _add_event(self, parsed) -> ScheduleResponse:
        \"\"\"添加日程\"\"\"
        if not parsed.entities.get("time"):
            return ScheduleResponse(False, "请告诉我具体的时间")
        
        title = parsed.entities.get("title", "未命名事件")
        start_time = parsed.entities["time"]
        duration = parsed.entities.get("duration", 60)
        
        event = Event(title, start_time, duration)
        self.events.append(event)
        self.events.sort(key=lambda e: e.start_time)
        
        # 记住这个日程
        self.memory.remember_interaction(
            f"添加日程: {title}",
            f"已添加: {title} 在 {start_time.strftime(\'%m-%d %H:%M\')}"
        )
        
        return ScheduleResponse(
            success=True,
            message=f"✅ 已添加「{title}」在 {start_time.strftime(\'%m-%d %H:%M\')}，时长 {duration} 分钟",
            data=event
        )
    
    def _query_events(self, parsed) -> ScheduleResponse:
        \"\"\"查询日程\"\"\"
        target_date = parsed.entities.get("time")
        
        if target_date:
            # 查询特定日期
            events_on_date = [
                e for e in self.events
                if e.start_time.date() == target_date.date()
            ]
            
            if not events_on_date:
                return ScheduleResponse(
                    success=True,
                    message=f"{target_date.strftime(\'%m-%d\')} 没有日程安排"
                )
            
            lines = [f"{target_date.strftime(\'%m-%d\')} 的日程："]
            for e in events_on_date:
                lines.append(f"  📅 {e.start_time.strftime(\'%H:%M\')} - {e.title}")
            
            return ScheduleResponse(True, "\\n".join(lines))
        else:
            # 查询今天
            return self._get_schedule(parsed)
    
    def _get_schedule(self, parsed) -> ScheduleResponse:
        \"\"\"获取日程\"\"\"
        today = datetime.now().date()
        today_events = [
            e for e in self.events
            if e.start_time.date() == today
        ]
        
        if not today_events:
            return ScheduleResponse(True, "今天没有日程安排 🎉")
        
        lines = ["今天的日程："]
        for e in today_events:
            lines.append(f"  📅 {e.start_time.strftime(\'%H:%M\')} - {e.title}")
        
        return ScheduleResponse(True, "\\n".join(lines))
    
    def _delete_event(self, parsed) -> ScheduleResponse:
        \"\"\"删除日程\"\"\"
        target_date = parsed.entities.get("time")
        title = parsed.entities.get("title", "")
        
        for i, e in enumerate(self.events):
            if target_date and e.start_time.date() == target_date.date():
                if not title or title in e.title:
                    deleted = self.events.pop(i)
                    return ScheduleResponse(
                        True,
                        f"已删除「{deleted.title}」"
                    )
        
        return ScheduleResponse(False, "没找到要删除的日程")
    
    def check_conflicts(self, start_time: datetime, duration: int = 60) -> List[Event]:
        \"\"\"检查时间冲突\"\"\"
        end_time = start_time + timedelta(minutes=duration)
        conflicts = []
        
        for event in self.events:
            if (
                event.start_time <= start_time < event.end_time or
                event.start_time < end_time <= event.end_time or
                start_time <= event.start_time and end_time >= event.end_time
            ):
                conflicts.append(event)
        
        return conflicts
    
    def suggest_available_slots(self, date: datetime, duration: int = 60) -> List[str]:
        \"\"\"建议可用时间段\"\"\"
        busy_slots = [
            (e.start_time, e.end_time)
            for e in self.events
            if e.start_time.date() == date.date()
        ]
        
        suggestions = []
        current = date.replace(hour=9, minute=0)  # 工作日开始
        
        while current.hour < 18:
            slot_end = current + timedelta(minutes=duration)
            if slot_end.hour <= 18:
                is_available = not any(
                    start <= current and end > current or
                    start < slot_end and end >= slot_end or
                    current <= start and slot_end >= end
                    for start, end in busy_slots
                )
                if is_available:
                    suggestions.append(current.strftime("%H:%M"))
            current += timedelta(minutes=30)
        
        return suggestions


if __name__ == "__main__":
    manager = ScheduleManager()
    
    # 测试对话
    commands = [
        "明天上午10点开会",
        "查看明天的安排",
        "后天晚上8点瑜伽课",
        "明天下午3点有个面试"
    ]
    
    print("=" * 50)
    print("📅 个人日程管家演示")
    print("=" * 50)
    
    for cmd in commands:
        print(f"\\n👤 {cmd}")
        response = manager.process(cmd)
        print(f"🤖 {response.message}")
    
    # 检查冲突
    from datetime import datetime
    conflicts = manager.check_conflicts(
        datetime.now().replace(hour=10, minute=0),
        60
    )
    if conflicts:
        print(f"\\n⚠️ 与以下日程冲突: {conflicts}")
    
    # 建议时间段
    from datetime import date
    slots = manager.suggest_available_slots(datetime.now(), 60)
    print(f"\\n💡 建议的时间段: {slots[:5]}...")
'''),
            ("requirements.txt", """fastapi==0.109.0
uvicorn==0.27.0
pydantic==2.5.0
google-api-python-client==2.116.0
chromadb==0.4.22
openai==1.12.0
"""),
            ("README.md", """# 个人日程管家

基于 NLU + 长期记忆的智能日程管理系统。

## 功能特性

- 🗣️ 自然语言日程管理
- 🧠 长期记忆用户偏好
- ⏰ 冲突检测
- 💡 智能时间建议

## 快速开始

```bash
pip install -r requirements.txt
python -m src.scheduler
```
"""),
        ]
    },
    "5": {
        "name": "多Agent协作系统",
        "dir": "multi-agent-system",
        "modules": [
            ("src/__init__.py", """\"\"\"多Agent协作系统源码包\"\"\"
__version__ = "0.1.0"
"""),
            ("src/agents/base.py", '''"""Agent 基类\"\"\"
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class AgentStatus(Enum):
    \"\"\"Agent 状态\"\"\"
    IDLE = "idle"
    WORKING = "working"
    WAITING = "waiting"
    DONE = "done"
    ERROR = "error"


@dataclass
class Task:
    \"\"\"任务对象\"\"\"
    id: str
    description: str
    status: str = "pending"
    assigned_to: Optional[str] = None
    result: Any = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class BaseAgent(ABC):
    \"\"\"Agent 基类\"\"\"
    
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.status = AgentStatus.IDLE
        self.current_task: Optional[Task] = None
        self.tools = []
        self.memory = []
    
    @abstractmethod
    def think(self, task: Task) -> str:
        \"\"\"思考过程\"\"\"
        pass
    
    @abstractmethod
    def act(self, task: Task) -> Any:
        \"\"\"执行动作\"\"\"
        pass
    
    def execute(self, task: Task) -> Dict:
        \"\"\"执行任务\"\"\"
        self.status = AgentStatus.WORKING
        self.current_task = task
        task.assigned_to = self.name
        
        try:
            thought = self.think(task)
            result = self.act(task)
            
            self.status = AgentStatus.DONE
            task.status = "completed"
            task.result = result
            task.completed_at = datetime.now()
            
            self.memory.append({
                "task": task.description,
                "thought": thought,
                "result": str(result)[:200]
            })
            
            return {
                "success": True,
                "agent": self.name,
                "thought": thought,
                "result": result
            }
        except Exception as e:
            self.status = AgentStatus.ERROR
            task.status = "failed"
            return {
                "success": False,
                "agent": self.name,
                "error": str(e)
            }
    
    def add_tool(self, tool):
        \"\"\"添加工具\"\"\"
        self.tools.append(tool)
    
    def get_memory(self) -> list:
        \"\"\"获取记忆\"\"\"
        return self.memory[-10:]  # 最近10条


if __name__ == "__main__":
    # 测试基类
    class TestAgent(BaseAgent):
        def think(self, task):
            return f"思考如何完成任务: {task.description}"
        
        def act(self, task):
            return f"完成: {task.description}"
    
    agent = TestAgent("测试Agent", "测试")
    task = Task(id="1", description="测试任务")
    
    result = agent.execute(task)
    print(f"Agent: {result[\'agent\']}")
    print(f"Thought: {result[\'thought\']}")
    print(f"Result: {result[\'result\']}")
'''),
            ("src/agents/planner.py", '''"""规划Agent - 负责任务分解和计划制定\"\"\"
from typing import List, Dict
from .base import BaseAgent, Task


class PlannerAgent(BaseAgent):
    \"\"\"规划Agent\"\"\"
    
    def __init__(self):
        super().__init__("Planner", "任务规划")
        self.planning_template = """
你是一个任务规划专家。请将以下任务分解成具体的子任务。

主任务: {task}

请按以下格式输出：
1. 子任务1 - 具体做什么
2. 子任务2 - 具体做什么
...
"""
    
    def think(self, task: Task) -> str:
        \"\"\"思考如何分解任务\"\"\"
        return f"分析任务「{task.description}」的结构和依赖关系..."
    
    def act(self, task: Task) -> List[Task]:
        \"\"\"分解任务\"\"\"
        # 简化的任务分解逻辑
        subtasks = self._decompose_task(task.description)
        return subtasks
    
    def _decompose_task(self, description: str) -> List[Task]:
        \"\"\"根据描述分解任务\"\"\"
        # 模拟智能分解
        keywords = {
            "研究": ["搜索资料", "整理信息", "撰写报告"],
            "开发": ["需求分析", "编码实现", "测试验证"],
            "分析": ["数据收集", "数据分析", "得出结论"],
            "审查": ["代码审查", "问题汇总", "改进建议"]
        }
        
        subtask_list = ["搜索相关资料", "整理关键信息", "生成最终报告"]
        
        for keyword, tasks in keywords.items():
            if keyword in description:
                subtask_list = tasks
                break
        
        subtasks = [
            Task(
                id=f"{description[:10]}_{i}",
                description=subtask,
                status="pending"
            )
            for i, subtask in enumerate(subtask_list)
        ]
        
        return subtasks
    
    def plan_with_dependencies(self, description: str) -> Dict[str, List[str]]:
        \"\"\"带依赖的计划\"\"\"
        subtasks = self._decompose_task(description)
        
        dependencies = {}
        for i, subtask in enumerate(subtasks):
            if i > 0:
                dependencies[subtask.id] = [subtasks[i-1].id]
            else:
                dependencies[subtask.id] = []
        
        return {
            "tasks": subtasks,
            "dependencies": dependencies,
            "execution_order": [t.id for t in subtasks]
        }


if __name__ == "__main__":
    planner = PlannerAgent()
    
    task = Task(id="main_1", description="研究AI Agent的最新发展")
    result = planner.execute(task)
    
    print("=" * 50)
    print("📋 规划Agent演示")
    print("=" * 50)
    print(f"Thought: {result[\'thought\']}")
    print("\\n分解的子任务:")
    for i, subtask in enumerate(result[\'result\'], 1):
        print(f"  {i}. {subtask.description}")
'''),
            ("src/agents/executor.py", '''"""执行Agent - 负责具体任务执行\"\"\"
from typing import Any, Dict
from .base import BaseAgent, Task


class ExecutorAgent(BaseAgent):
    \"\"\"执行Agent\"\"\"
    
    def __init__(self):
        super().__init__("Executor", "任务执行")
        self.available_tools = {
            "search": self._tool_search,
            "write": self._tool_write,
            "code": self._tool_code,
            "analyze": self._tool_analyze,
        }
    
    def think(self, task: Task) -> str:
        \"\"\"思考如何执行任务\"\"\"
        return f"分析任务「{task.description}」的执行方案..."
    
    def act(self, task: Task) -> Any:
        \"\"\"执行任务\"\"\"
        # 根据任务类型选择工具
        result = self._dispatch_task(task.description)
        return result
    
    def _dispatch_task(self, description: str) -> str:
        \"\"\"分发任务到具体工具\"\"\"
        desc_lower = description.lower()
        
        if "搜索" in description or "查找" in description:
            return self.available_tools["search"](description)
        elif "撰写" in description or "写" in description:
            return self.available_tools["write"](description)
        elif "代码" in description or "编程" in description:
            return self.available_tools["code"](description)
        elif "分析" in description:
            return self.available_tools["analyze"](description)
        else:
            return f"执行通用任务: {description}"
    
    def _tool_search(self, query: str) -> str:
        \"\"\"搜索工具\"\"\"
        return f"搜索结果: 关于「{query}」的相关信息已找到..."
    
    def _tool_write(self, content: str) -> str:
        \"\"\"写作工具\"\"\"
        return f"已撰写文档: {content[:50]}..."
    
    def _tool_code(self, requirement: str) -> str:
        \"\"\"编码工具\"\"\"
        return f"代码已生成: 实现 {requirement[:30]} 的功能模块"
    
    def _tool_analyze(self, subject: str) -> str:
        \"\"\"分析工具\"\"\"
        return f"分析完成: {subject} 的关键发现：1. 要点A 2. 要点B"


if __name__ == "__main__":
    executor = ExecutorAgent()
    
    task = Task(id="exec_1", description="搜索AI Agent最新资讯")
    result = executor.execute(task)
    
    print("=" * 50)
    print("⚙️ 执行Agent演示")
    print("=" * 50)
    print(f"Thought: {result[\'thought\']}")
    print(f"Result: {result[\'result\']}")
'''),
            ("src/agents/reviewer.py", '''"""审核Agent - 负责结果审查和质量把控\"\"\"
from typing import List, Dict, Any
from .base import BaseAgent, Task


class ReviewResult:
    \"\"\"审查结果\"\"\"
    def __init__(self, approved: bool, score: int, comments: List[str], suggestions: List[str]):
        self.approved = approved
        self.score = score
        self.comments = comments
        self.suggestions = suggestions


class ReviewerAgent(BaseAgent):
    \"\"\"审核Agent\"\"\"
    
    def __init__(self):
        super().__init__("Reviewer", "质量审核")
        self.review_standards = {
            "completeness": 0.3,  # 完整性
            "accuracy": 0.4,      # 准确性
            "clarity": 0.2,       # 清晰度
            "efficiency": 0.1     # 效率
        }
    
    def think(self, task: Task) -> str:
        \"\"\"思考审核标准\"\"\"
        return f"根据质量标准审核任务「{task.description}」的结果..."
    
    def act(self, task: Task) -> ReviewResult:
        \"\"\"执行审核\"\"\"
        result = task.result if task.result else "无结果"
        
        # 简化审核逻辑
        score = self._calculate_score(result)
        approved = score >= 60
        comments = self._generate_comments(result, score)
        suggestions = self._generate_suggestions(score)
        
        return ReviewResult(
            approved=approved,
            score=score,
            comments=comments,
            suggestions=suggestions
        )
    
    def _calculate_score(self, result: Any) -> int:
        \"\"\"计算评分\"\"\"
        result_str = str(result)
        
        score = 70  # 基础分
        
        # 根据结果内容调整
        if len(result_str) > 100:
            score += 10
        if "完成" in result_str or "成功" in result_str:
            score += 10
        if "错误" in result_str or "失败" in result_str:
            score -= 30
        
        return min(100, max(0, score))
    
    def _generate_comments(self, result: Any, score: int) -> List[str]:
        \"\"\"生成评语\"\"\"
        comments = []
        
        if score >= 90:
            comments.append("优秀！任务完成得非常出色")
        elif score >= 70:
            comments.append("良好，满足基本要求")
        elif score >= 60:
            comments.append("及格，需要小幅改进")
        else:
            comments.append("不合格，需要重新执行")
        
        comments.append(f"任务结果: {str(result)[:50]}...")
        
        return comments
    
    def _generate_suggestions(self, score: int) -> List[str]:
        \"\"\"生成改进建议\"\"\"
        suggestions = []
        
        if score < 90:
            suggestions.append("建议增加更多细节内容")
        if score < 70:
            suggestions.append("建议重新检查任务目标")
        if score < 60:
            suggestions.append("需要重新执行此任务")
        
        return suggestions[:3]
    
    def batch_review(self, tasks: List[Task]) -> Dict[str, Any]:
        \"\"\"批量审核\"\"\"
        results = []
        total_score = 0
        
        for task in tasks:
            if task.result:
                review = self.act(task)
                results.append({
                    "task_id": task.id,
                    "approved": review.approved,
                    "score": review.score
                })
                total_score += review.score
        
        avg_score = total_score / len(tasks) if tasks else 0
        
        return {
            "total_tasks": len(tasks),
            "reviewed": len(results),
            "average_score": avg_score,
            "all_approved": all(r["approved"] for r in results),
            "details": results
        }


if __name__ == "__main__":
    reviewer = ReviewerAgent()
    
    # 模拟任务结果
    task = Task(id="review_1", description="生成研究报告")
    task.result = "报告已生成，包含5个章节，共5000字"
    
    result = reviewer.execute(task)
    review = result[\'result\']
    
    print("=" * 50)
    print("🔍 审核Agent演示")
    print("=" * 50)
    print(f"审核通过: {\\'✅\\' if review.approved else \\'❌\\'}")
    print(f"评分: {review.score}/100")
    print("\\n评语:")
    for c in review.comments:
        print(f"  - {c}")
    print("\\n建议:")
    for s in review.suggestions:
        print(f"  - {s}")
'''),
            ("src/orchestrator.py", '''"""多Agent协调器 - 管理Agent间的协作\"\"\"
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from .agents.base import BaseAgent, Task, AgentStatus
from .agents.planner import PlannerAgent
from .agents.executor import ExecutorAgent
from .agents.reviewer import ReviewerAgent


@dataclass
class WorkflowState:
    \"\"\"工作流状态\"\"\"
    status: str  # running, completed, failed
    current_step: int
    total_steps: int
    results: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)


class MultiAgentOrchestrator:
    \"\"\"多Agent协调器\"\"\"
    
    def __init__(self):
        # 创建 Agent 实例
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.reviewer = ReviewerAgent()
        
        self.agents = {
            "planner": self.planner,
            "executor": self.executor,
            "reviewer": self.reviewer
        }
        
        self.workflow_state: Optional[WorkflowState] = None
    
    def run_workflow(self, task_description: str, max_iterations: int = 3) -> Dict:
        \"\"\"运行完整的工作流\"\"\"
        print("=" * 60)
        print("🚀 多Agent协作工作流启动")
        print("=" * 60)
        print(f"📌 任务: {task_description}")
        print()
        
        # 初始化工作流状态
        self.workflow_state = WorkflowState(
            status="running",
            current_step=0,
            total_steps=max_iterations
        )
        
        # 第一步：规划
        print("📋 [Step 1/3] 规划Agent分解任务...")
        planning_task = Task(
            id="planning",
            description=task_description
        )
        planning_result = self.planner.execute(planning_task)
        
        if not planning_result["success"]:
            return self._handle_failure("规划失败", planning_result)
        
        subtasks = planning_result["result"]
        self.workflow_state.results["subtasks"] = [
            {"id": t.id, "description": t.description, "status": t.status}
            for t in subtasks
        ]
        print(f"   分解为 {len(subtasks)} 个子任务")
        print()
        
        # 执行循环
        iteration = 0
        all_approved = False
        
        while iteration < max_iterations and not all_approved:
            iteration += 1
            self.workflow_state.current_step = iteration
            print(f"⚙️  [Iteration {iteration}/{max_iterations}]")
            
            # 执行所有子任务
            task_results = []
            for subtask in subtasks:
                if subtask.status == "completed":
                    continue
                
                print(f"   执行: {subtask.description}")
                result = self.executor.execute(subtask)
                task_results.append(result)
                
                if not result["success"]:
                    print(f"   ❌ 执行失败: {result.get(\'error\')}")
                else:
                    print(f"   ✅ 完成")
                    subtask.result = result["result"]
                    subtask.status = "completed"
            
            print()
            
            # 审核结果
            print("🔍 [审核阶段]")
            review_results = self.reviewer.batch_review(subtasks)
            print(f"   平均分: {review_results[\'average_score\']:.1f}/100")
            print(f"   全部通过: {\\'✅\\' if review_results[\'all_approved\'] else \\'❌\\'}")
            
            all_approved = review_results["all_approved"]
            
            if not all_approved and iteration < max_iterations:
                print(f"   📝 部分任务未通过，准备重新执行...")
                print()
        
        print()
        
        # 最终结果
        self.workflow_state.status = "completed" if all_approved else "failed"
        
        print("=" * 60)
        print("📊 工作流执行完成")
        print("=" * 60)
        print(f"状态: {\\'✅ 全部完成\\' if all_approved else \\'⚠️ 部分完成\\'}")
        print(f"总任务数: {len(subtasks)}")
        print(f"完成数: {sum(1 for t in subtasks if t.status == \'completed\')}")
        print(f"迭代次数: {iteration}")
        
        return {
            "success": all_approved,
            "task_description": task_description,
            "subtasks": subtasks,
            "iterations": iteration,
            "workflow_state": self.workflow_state
        }
    
    def _handle_failure(self, message: str, result: Dict) -> Dict:
        \"\"\"处理失败\"\"\"
        self.workflow_state.status = "failed"
        self.workflow_state.errors.append(message)
        
        return {
            "success": False,
            "error": message,
            "details": result
        }


if __name__ == "__main__":
    orchestrator = MultiAgentOrchestrator()
    
    # 运行工作流
    result = orchestrator.run_workflow("研究AI Agent的最新发展趋势并生成报告")
    
    print("\\n最终子任务状态：")
    for task_info in result["subtasks"]:
        status_icon = "✅" if task_info["status"] == "completed" else "❌"
        print(f"  {status_icon} {task_info[\'description\']}")
'''),
            ("requirements.txt", """openai==1.12.0
langchain==0.1.4
pydantic==2.5.0
asyncio==3.4.3
websocket-client==1.7.0
"""),
            ("README.md", """# 多Agent协作系统

模拟真实团队的多Agent协作系统，包含规划、执行、审核Agent。

## 功能特性

- 📋 Planner Agent - 任务规划与分解
- ⚙️ Executor Agent - 具体任务执行
- 🔍 Reviewer Agent - 结果审核与反馈
- 🔄 自动迭代优化

## 快速开始

```bash
pip install -r requirements.txt
python -m src.orchestrator
```
"""),
        ]
    }
}


def print_banner():
    """打印横幅"""
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║        🎓 AI Agent开发者21天修炼 - Day 15                  ║
║                                                          ║
║        🏗️  项目脚手架生成器                                ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)


def list_project_types():
    """列出所有项目类型"""
    print("\n📚 请选择你的毕业项目类型：\n")
    for key, project in PROJECT_TYPES.items():
        print(f"  [{key}] {project['name']}")
    print()


def create_project_scaffold(project_key: str) -> bool:
    """创建项目脚手架"""
    if project_key not in PROJECT_TYPES:
        print(f"❌ 无效的项目类型: {project_key}")
        return False
    
    project = PROJECT_TYPES[project_key]
    project_name = project["name"]
    project_dir = project["dir"]
    base_path = Path(__file__).parent.parent.parent / "my-projects" / project_dir
    
    print(f"\n🚀 正在创建项目: {project_name}")
    print(f"📁 目录: {base_path}")
    
    # 创建目录
    base_path.mkdir(parents=True, exist_ok=True)
    
    # 创建所有文件
    files_created = 0
    for file_path, content in project["modules"]:
        full_path = base_path / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 检查是否是目录创建指令
        if file_path == "src/__init__.py" or file_path.endswith(".py") or file_path.endswith(".txt") or file_path.endswith(".md") or file_path.endswith(".example"):
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  ✅ 创建: {file_path}")
            files_created += 1
    
    print(f"\n✅ 项目创建完成！共创建 {files_created} 个文件")
    print(f"\n📝 下一步操作：")
    print(f"  cd ../my-projects/{project_dir}")
    print(f"  pip install -r requirements.txt")
    print(f"  python src/*.py  # 运行演示")
    
    return True


def main():
    """主函数"""
    print_banner()
    
    while True:
        list_project_types()
        
        choice = input("\n请输入项目编号 (1-5)，或输入 'q' 退出: ").strip()
        
        if choice.lower() == 'q':
            print("\n👋 再见！祝你的毕业项目顺利！\n")
            break
        
        if choice in PROJECT_TYPES:
            project = PROJECT_TYPES[choice]
            print(f"\n✅ 已选择: {project['name']}")
            
            confirm = input("是否创建该项目脚手架？(y/n): ").strip().lower()
            if confirm == 'y':
                create_project_scaffold(choice)
            else:
                print("取消创建。")
        else:
            print(f"\n❌ 无效选择，请输入 1-5 之间的数字")


if __name__ == "__main__":
    main()
