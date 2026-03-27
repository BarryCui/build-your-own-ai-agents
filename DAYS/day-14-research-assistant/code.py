#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Day 14: 🏆 中场项目 — 研究助手
================================
本代码演示如何组合Browser Agent + Memory Agent + Tool Agent，
构建一个真正的研究助手。

核心架构：
1. BrowserAgent  - 搜索和抓取网页
2. MemoryAgent  - 存储和检索研究资料（RAG）
3. ResearchAssistant - 协调以上两个Agent完成研究任务

研究流程：
用户输入主题 → 搜索 → 抓取 → 存储 → 整理 → 生成报告

作者：AI Agent课程
"""

import time
import json
import uuid
import os
import re
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

# ============================================================
# 第一部分：配置和常量
# ============================================================

class Config:
    """全局配置"""
    # 数据存储路径
    DATA_DIR = "./day14_data"
    CHROMADB_PATH = os.path.join(DATA_DIR, "chromadb")
    CACHE_DIR = os.path.join(DATA_DIR, "cache")
    
    # 研究助手配置
    DEFAULT_SEARCH_RESULTS = 5
    DETAILED_SEARCH_RESULTS = 10
    DEFAULT_TOP_K = 3  # RAG检索的记忆数量
    FETCH_TIMEOUT = 30  # 秒
    REQUEST_DELAY = 1.0  # 请求间隔（秒）
    
    # Demo模式配置
    DEMO_MODE = True  # True时不调用真实API，使用模拟数据
    
    @classmethod
    def ensure_dirs(cls):
        """确保数据目录存在"""
        os.makedirs(cls.CHROMADB_PATH, exist_ok=True)
        os.makedirs(cls.CACHE_DIR, exist_ok=True)


# ============================================================
# 第二部分：辅助工具
# ============================================================

def generate_id(prefix="id"):
    """生成唯一ID"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}_{int(time.time())}"


def format_timestamp(ts=None):
    """格式化时间戳"""
    if ts is None:
        ts = time.time()
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text, max_length=200):
    """截断文本并添加省略号"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def clean_text(text):
    """清理文本，移除多余空白"""
    if not text:
        return ""
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# ============================================================
# 第三部分：Browser Agent
# ============================================================

class BrowserAgent:
    """
    浏览器Agent - 负责搜索和抓取网页
    
    核心能力：
    1. search()         - 搜索互联网，返回相关网页列表
    2. fetch_page()     - 获取网页HTML
    3. extract_article() - 提取文章正文
    4. fetch_and_extract() - 一站式抓取并提取
    
    支持两种模式：
    - Demo模式：使用模拟数据，便于演示
    - 真实模式：调用requests + BeautifulSoup抓取真实网页
    """
    
    def __init__(self, demo_mode=True):
        """
        初始化BrowserAgent
        
        Args:
            demo_mode: 是否使用Demo模式（不发起真实请求）
        """
        self.demo_mode = demo_mode
        self.session = None
        self.request_count = 0
        
        # Demo模式下的模拟搜索结果
        self._demo_articles = [
            {
                "id": "art_001",
                "title": "AI Agent的发展现状与未来趋势",
                "url": "https://example.com/ai-agent-trends",
                "source": "科技前沿",
                "date": "2024-01-15",
                "content": """
                人工智能代理（AI Agent）是当前AI领域最热门的研究方向之一。
                不同于传统的对话AI，Agent具备自主规划、工具使用和多步骤推理能力。
                
                主要发展趋势：
                1. 自主性增强：从"问答"向"自主执行"转变
                2. 多模态融合：整合文本、图像、语音等多种信息
                3. 长期记忆：向量数据库让Agent能够记住更多信息
                4. 工具生态：与外部API和工具的深度集成
                
                应用领域正在快速扩展，从最初的编码辅助，
                延伸到科学研究、医疗诊断、法律分析等专业领域。
                """,
                "summary": "AI Agent正从问答向自主执行转变，多模态融合和工具集成是主要趋势"
            },
            {
                "id": "art_002",
                "title": "大语言模型在Agent系统中的应用",
                "url": "https://example.com/llm-agent",
                "source": "AI研究",
                "date": "2024-01-12",
                "content": """
                大语言模型（LLM）是AI Agent的核心"大脑"。
                GPT-4、Claude 2等模型展现了强大的推理和规划能力，
                使构建可靠的Agent系统成为可能。
                
                LLM在Agent中的关键作用：
                1. 任务分解：将复杂任务分解为可执行的子步骤
                2. 工具选择：判断何时应该使用何种工具
                3. 自我纠错：在执行过程中发现并修正错误
                4. 自然语言输出：生成人类可理解的响应
                
                当前挑战包括：
                - 幻觉问题：Agent可能生成看似合理但错误的信息
                - 推理成本：复杂的推理需要大量计算资源
                - 安全性：Agent执行操作时需要适当的防护措施
                """,
                "summary": "LLM为Agent提供推理和规划能力，但幻觉问题和安全性仍是挑战"
            },
            {
                "id": "art_003",
                "title": "AI Agent在各行业的应用案例分析",
                "url": "https://example.com/agent-cases",
                "source": "行业观察",
                "date": "2024-01-10",
                "content": """
                AI Agent正在渗透到各行各业，以下是几个典型应用场景：
                
                1. 软件开发
                - GitHub Copilot：代码补全和生成
                - Devin：自主完成整个软件项目
                - 自动化测试和部署
                
                2. 科学研究
                - 文献检索和综述
                - 实验数据分析和假设生成
                - 论文写作辅助
                
                3. 金融服务
                - 智能投顾和资产管理
                - 风险评估和欺诈检测
                - 客户服务自动化
                
                4. 医疗健康
                - 病历分析和诊断建议
                - 药物研发加速
                - 患者随访管理
                
                5. 教育领域
                - 个性化学习路径规划
                - 智能答疑和作业批改
                - 自适应测验系统
                """,
                "summary": "AI Agent在软件开发、科研、金融、医疗、教育等领域都有成功应用"
            },
            {
                "id": "art_004",
                "title": "构建自己的AI Agent：技术指南",
                "url": "https://example.com/build-agent",
                "source": "技术教程",
                "date": "2024-01-08",
                "content": """
                构建一个AI Agent需要以下几个核心组件：
                
                1. 规划模块（Planning）
                - 任务分解：将复杂目标拆解为子任务
                - 自我反思：评估执行效果并优化
                
                2. 记忆模块（Memory）
                - 短期记忆：当前对话上下文
                - 长期记忆：向量数据库存储的历史信息
                
                3. 工具模块（Tools）
                - API调用：搜索、数据库、文件操作
                - 代码执行：运行Python、Shell等
                - 网页浏览：抓取和处理网页内容
                
                4. 执行模块（Action）
                - 工具调用：选择并执行合适的工具
                - 结果处理：解析工具返回结果
                
                推荐的技术栈：
                - LLM：GPT-4、Claude、Llama等
                - 向量数据库：ChromaDB、Milvus、Pinecone
                - 框架：LangChain、LlamaIndex、CrewAI
                """,
                "summary": "构建AI Agent需要规划、记忆、工具、执行四大模块，推荐使用LangChain等框架"
            },
            {
                "id": "art_005",
                "title": "AI Agent的伦理与安全挑战",
                "url": "https://example.com/agent-ethics",
                "source": "深度思考",
                "date": "2024-01-05",
                "content": """
                随着AI Agent变得越来越强大和自主，
                其带来的伦理和安全挑战也日益受到关注。
                
                主要挑战：
                
                1. 责任归属
                - Agent自主决策造成损害时，谁该负责？
                - 开发者、运营商还是用户？
                
                2. 隐私保护
                - Agent需要访问大量个人数据
                - 如何在便利性和隐私之间取得平衡？
                
                3. 恶意使用
                - 自动化网络攻击
                - 虚假信息生成
                - 深度伪造
                
                4. 偏见与公平
                - Agent可能继承训练数据中的偏见
                - 如何确保决策的公平性？
                
                5. 经济影响
                - 自动化对就业市场的冲击
                - 技术鸿沟的扩大
                
                解决方案：
                - 建立AI Agent的伦理准则
                - 开发安全防护机制
                - 加强监管和透明度
                - 推动多方利益相关者对话
                """,
                "summary": "AI Agent带来责任归属、隐私、恶意使用等挑战，需要建立伦理准则和监管机制"
            }
        ]
        
        print(f"\n🌐 BrowserAgent初始化完成 (Demo模式: {demo_mode})")
    
    def _init_session(self):
        """初始化HTTP会话"""
        if self.session is None:
            import requests
            self.session = requests.Session()
            self.session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
    
    def search(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        搜索互联网，返回相关网页列表
        
        Args:
            query: 搜索关键词
            num_results: 返回的结果数量
        
        Returns:
            搜索结果列表，每项包含 title, url, snippet
        """
        print(f"\n🔍 搜索: {query} (需要 {num_results} 个结果)")
        
        if self.demo_mode:
            # Demo模式：返回模拟的搜索结果
            time.sleep(0.5)  # 模拟网络延迟
            
            # 根据query筛选相关文章
            relevant_articles = []
            for article in self._demo_articles:
                # 简单的关键词匹配
                if any(kw in article['title'] + article['content'] for kw in query.split()):
                    relevant_articles.append(article)
            
            # 如果没有匹配的，返回所有（作为演示）
            if not relevant_articles:
                relevant_articles = self._demo_articles[:num_results]
            
            results = []
            for art in relevant_articles[:num_results]:
                results.append({
                    "id": art['id'],
                    "title": art['title'],
                    "url": art['url'],
                    "snippet": art['summary'],
                    "source": art.get('source', 'Unknown')
                })
            
            print(f"   ✅ 找到 {len(results)} 个搜索结果")
            return results
        
        # 真实模式：调用搜索API
        # 实际项目中，这里应该调用DuckDuckGo API、Google Custom Search等
        try:
            self._init_session()
            # ... 调用真实API的代码
            return []
        except Exception as e:
            print(f"   ❌ 搜索失败: {e}")
            return []
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        获取网页HTML内容
        
        Args:
            url: 网页URL
        
        Returns:
            HTML内容，失败返回None
        """
        if self.demo_mode:
            time.sleep(0.3)
            return "<html><body><h1>Demo Page</h1></body></html>"
        
        try:
            self._init_session()
            response = self.session.get(url, timeout=Config.FETCH_TIMEOUT)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"   ❌ 获取页面失败: {e}")
            return None
    
    def extract_article(self, html: str, url: str = "") -> Dict:
        """
        从HTML中提取文章内容
        
        Args:
            html: 网页HTML
            url: 来源URL（用于元数据）
        
        Returns:
            提取的文章信息字典
        """
        if not html:
            return {}
        
        if self.demo_mode:
            # Demo模式：从demo数据中查找
            for art in self._demo_articles:
                if art['url'] == url or not url:
                    return art
            # 如果没找到，返回第一个作为示例
            return self._demo_articles[0]
        
        # 真实模式：使用BeautifulSoup解析
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html, 'html.parser')
            
            # 移除script和style标签
            for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
                tag.decompose()
            
            # 提取标题
            title = ""
            for selector in ['h1', 'article h1', '.article-title', '[itemprop="headline"]']:
                el = soup.select_one(selector)
                if el:
                    title = el.get_text(strip=True)
                    break
            
            # 提取正文
            content = ""
            for selector in ['article', '.article-content', '.post-content', 'main']:
                el = soup.select_one(selector)
                if el:
                    paragraphs = el.select('p')
                    if paragraphs:
                        content = '\n\n'.join(p.get_text(strip=True) for p in paragraphs)
                        break
            
            # 提取日期
            date = ""
            time_el = soup.select_one('time[datetime]')
            if time_el:
                date = time_el.get('datetime', '')
            
            return {
                "title": title,
                "content": content,
                "date": date,
                "url": url
            }
            
        except Exception as e:
            print(f"   ❌ 解析HTML失败: {e}")
            return {}
    
    def fetch_and_extract(self, search_result: Dict) -> Dict:
        """
        一站式抓取并提取文章
        
        Args:
            search_result: 搜索结果字典（包含url）
        
        Returns:
            提取的文章信息
        """
        url = search_result.get('url', '')
        title = search_result.get('title', '')
        
        print(f"   📄 抓取: {truncate_text(title, 40)}")
        
        # 获取HTML
        html = self.fetch_page(url)
        if not html:
            return search_result
        
        # 提取内容
        article = self.extract_article(html, url)
        
        # 合并搜索结果和提取内容
        article['id'] = search_result.get('id', generate_id("art"))
        article['source'] = search_result.get('source', '')
        
        # 添加摘要（如果HTML解析没有生成）
        if not article.get('summary') and article.get('content'):
            article['summary'] = truncate_text(article['content'], 100)
        
        self.request_count += 1
        return article
    
    def fetch_multiple(self, search_results: List[Dict], max_count: int = 5) -> List[Dict]:
        """
        批量抓取多个网页
        
        Args:
            search_results: 搜索结果列表
            max_count: 最大抓取数量
        
        Returns:
            抓取结果列表
        """
        articles = []
        count = 0
        
        for result in search_results:
            if count >= max_count:
                break
            
            article = self.fetch_and_extract(result)
            if article.get('content'):
                articles.append(article)
                count += 1
            
            # 礼貌性延迟
            if not self.demo_mode:
                time.sleep(Config.REQUEST_DELAY)
        
        print(f"   ✅ 成功抓取 {len(articles)} 篇文章")
        return articles
    
    def close(self):
        """关闭会话"""
        if self.session:
            self.session.close()
            self.session = None


# ============================================================
# 第四部分：Memory Agent
# ============================================================

class MemoryAgent:
    """
    记忆Agent - 负责存储和检索研究资料
    
    核心能力：
    1. add_memory()        - 添加单条记忆
    2. add_memories()       - 批量添加记忆
    3. retrieve()           - 检索相关记忆
    4. chat()               - 基于记忆的对话（RAG）
    
    使用ChromaDB作为向量数据库存储记忆。
    支持Demo模式（使用内存模拟）。
    """
    
    def __init__(self, db_path: str = None, demo_mode: bool = True):
        """
        初始化MemoryAgent
        
        Args:
            db_path: ChromaDB数据存储路径
            demo_mode: 是否使用Demo模式
        """
        self.demo_mode = demo_mode
        self.db_path = db_path or Config.CHROMADB_PATH
        
        # 内存模拟存储
        self._memory_store: List[Dict] = []
        
        # 初始化向量数据库
        self._init_vector_store()
        
        print(f"\n🧠 MemoryAgent初始化完成 (Demo模式: {demo_mode})")
    
    def _init_vector_store(self):
        """初始化向量数据库"""
        if self.demo_mode:
            print("   使用内存模拟存储")
            return
        
        try:
            import chromadb
            os.makedirs(self.db_path, exist_ok=True)
            
            self.client = chromadb.PersistentClient(path=self.db_path)
            
            # 清理旧数据（演示用）
            try:
                self.client.delete_collection(name="research_memories")
            except:
                pass
            
            # 创建Collection
            from chromadb.utils import embedding_functions
            embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
            
            self.collection = self.client.create_collection(
                name="research_memories",
                embedding_function=embedding_fn
            )
            
            print("   ChromaDB初始化成功")
            
        except ImportError:
            print("   ⚠️ ChromaDB未安装，使用内存模拟")
            self.demo_mode = True
        except Exception as e:
            print(f"   ⚠️ ChromaDB初始化失败: {e}，使用内存模拟")
            self.demo_mode = True
    
    def add_memory(self, text: str, metadata: Dict = None) -> str:
        """
        添加一条记忆
        
        Args:
            text: 记忆内容
            metadata: 元数据（source, topic, date等）
        
        Returns:
            记忆ID
        """
        memory_id = generate_id("mem")
        
        if self.demo_mode:
            # Demo模式：简单存储到内存
            self._memory_store.append({
                "id": memory_id,
                "text": text,
                "metadata": metadata or {},
                "created_at": time.time()
            })
        else:
            # ChromaDB模式
            self.collection.add(
                documents=[text],
                ids=[memory_id],
                metadatas=[metadata] if metadata else None
            )
        
        return memory_id
    
    def add_article(self, article: Dict) -> str:
        """
        添加一篇文章作为记忆
        
        Args:
            article: 文章字典，包含 title, content, url, source, date
        
        Returns:
            记忆ID
        """
        # 使用摘要作为记忆内容
        content = article.get('content', '')
        summary = article.get('summary', '')
        
        # 如果有内容但没有摘要，生成一个
        if content and not summary:
            summary = truncate_text(content, 200)
        
        text = f"{article.get('title', '')}\n\n{summary or content}"
        
        metadata = {
            'source': article.get('source', ''),
            'url': article.get('url', ''),
            'date': article.get('date', ''),
            'type': 'article'
        }
        
        memory_id = self.add_memory(text, metadata)
        print(f"   💾 记忆已存储: {truncate_text(article.get('title', ''), 40)}")
        
        return memory_id
    
    def add_memories(self, articles: List[Dict]) -> List[str]:
        """
        批量添加文章记忆
        
        Args:
            articles: 文章列表
        
        Returns:
            添加的记忆ID列表
        """
        memory_ids = []
        
        for article in articles:
            try:
                memory_id = self.add_article(article)
                memory_ids.append(memory_id)
            except Exception as e:
                print(f"   ⚠️ 存储失败: {e}")
        
        print(f"   ✅ 已存储 {len(memory_ids)} 条记忆")
        return memory_ids
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        """
        检索相关记忆
        
        Args:
            query: 查询文本
            top_k: 返回的记忆数量
        
        Returns:
            相关记忆列表，按相似度排序
        """
        if top_k is None:
            top_k = Config.DEFAULT_TOP_K
        
        print(f"\n🔍 检索相关记忆: {truncate_text(query, 50)}")
        
        if self.demo_mode:
            # Demo模式：简单的关键词匹配
            query_words = set(query.lower().split())
            scored = []
            
            for mem in self._memory_store:
                mem_words = set(mem['text'].lower().split())
                # 计算重叠
                overlap = len(query_words & mem_words)
                if overlap > 0:
                    # 简单的相似度分数
                    score = overlap / max(len(query_words | mem_words), 1)
                    scored.append({
                        **mem,
                        'similarity': score,
                        'distance': 1 - score
                    })
            
            # 排序并返回Top-K
            scored.sort(key=lambda x: x['similarity'], reverse=True)
            results = scored[:top_k]
            
        else:
            # ChromaDB模式
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # 整理格式
            formatted = []
            if results["ids"] and results["ids"][0]:
                for i in range(len(results["ids"][0])):
                    formatted.append({
                        "id": results["ids"][0][i],
                        "text": results["documents"][0][i],
                        "distance": results["distances"][0][i],
                        "metadata": results["metadatas"][0][i] or {},
                        "similarity": 1 - results["distances"][0][i] / 2
                    })
            results = formatted
        
        print(f"   ✅ 找到 {len(results)} 条相关记忆")
        for r in results[:3]:
            print(f"      - {truncate_text(r['text'], 60)}")
            print(f"        (相似度: {r.get('similarity', 0)*100:.0f}%)")
        
        return results
    
    def chat(self, question: str, show_context: bool = True) -> str:
        """
        基于记忆回答问题（RAG）
        
        Args:
            question: 用户问题
            show_context: 是否显示上下文
        
        Returns:
            回答文本
        """
        # Step 1: 检索相关记忆
        memories = self.retrieve(question)
        
        # Step 2: 构建增强Prompt
        context_section = ""
        if memories:
            context_section = "\n\n【相关研究资料】\n"
            for i, mem in enumerate(memories, 1):
                source = mem.get('metadata', {}).get('source', 'Unknown')
                context_section += f"{i}. {truncate_text(mem['text'], 150)}\n"
                context_section += f"   (来源: {source})\n\n"
        else:
            context_section = "\n\n【相关研究资料】\n(没有找到相关的研究资料)"
        
        # Step 3: 构建完整Prompt
        system_prompt = """你是一个专业的研究助手，有访问研究资料库的能力。
当你看到【相关研究资料】时，请基于这些资料回答用户的问题。
如果资料中没有相关信息，请如实说明。
请用结构化的方式组织回答，适当引用来源。"""
        
        full_prompt = f"{system_prompt}\n{context_section}\n【用户问题】\n{question}"
        
        if show_context:
            print(f"\n📋 检索到 {len(memories)} 条相关研究资料")
        
        # Step 4: 生成回答（Demo模式）
        if self.demo_mode:
            return self._demo_response(question, memories)
        
        return "（需要配置OpenAI API才能生成真实回答）"
    
    def _demo_response(self, question: str, memories: List[Dict]) -> str:
        """Demo模式的回答生成"""
        if not memories:
            return """抱歉，我在研究资料库中没有找到与您问题相关的内容。

建议：
1. 尝试用不同的关键词搜索
2. 扩大研究范围，获取更多资料
3. 或者换个问题试试"""
        
        # 基于最相关的记忆生成回答
        best = memories[0]
        similarity = best.get('similarity', 0) * 100
        
        responses = [
            f"""根据我的研究资料分析：

## 主要发现

{truncate_text(best['text'], 300)}

## 信息来源

- **{best.get('metadata', {}).get('source', 'Unknown')}**
- URL: {best.get('metadata', {}).get('url', 'N/A')}

---

> 💡 这是相似度最高({similarity:.0f}%)的参考资料。如需更详细的内容，可以进一步提问。"""
        ]
        
        return responses[0]
    
    def get_stats(self) -> Dict:
        """获取记忆库统计信息"""
        if self.demo_mode:
            count = len(self._memory_store)
        else:
            try:
                count = self.collection.count()
            except:
                count = 0
        
        return {
            "total_memories": count,
            "mode": "Demo" if self.demo_mode else "ChromaDB"
        }
    
    def clear_all(self):
        """清空所有记忆"""
        if self.demo_mode:
            self._memory_store = []
        else:
            try:
                self.client.delete_collection(name="research_memories")
                self._init_vector_store()
            except:
                pass
        print("🗑️  所有记忆已清空")


# ============================================================
# 第五部分：Research Assistant（组合Agent）
# ============================================================

class ResearchAssistant:
    """
    研究助手 - 组合BrowserAgent和MemoryAgent
    
    这是本项目的核心类，协调两个Agent完成研究任务。
    
    工作流程：
    1. research(topic)    - 执行完整研究流程
    2. query(question)    - 基于记忆回答问题
    3. get_report()       - 获取研究报告
    """
    
    def __init__(self, demo_mode: bool = True):
        """
        初始化研究助手
        
        Args:
            demo_mode: 是否使用Demo模式
        """
        self.demo_mode = demo_mode
        
        print("\n" + "="*60)
        print("🏆 初始化研究助手")
        print("="*60)
        
        # 确保数据目录存在
        Config.ensure_dirs()
        
        # 初始化子Agent
        print("\n📦 初始化子模块...")
        self.browser = BrowserAgent(demo_mode=demo_mode)
        self.memory = MemoryAgent(demo_mode=demo_mode)
        
        # 研究结果存储
        self.current_topic = None
        self.research_report = None
        self.articles_collected = []
        
        # 执行统计
        self.stats = {
            "research_count": 0,
            "query_count": 0,
            "articles_stored": 0
        }
        
        print("\n✅ 研究助手初始化完成！")
        print(f"   运行模式: {'Demo' if demo_mode else 'Production'}")
    
    def research(
        self,
        topic: str,
        depth: str = "basic",
        save_to_memory: bool = True
    ) -> Dict:
        """
        执行完整的研究流程
        
        Args:
            topic: 研究主题
            depth: 研究深度 "basic" 或 "detailed"
            save_to_memory: 是否保存到记忆库
        
        Returns:
            研究结果字典
        """
        print("\n" + "="*60)
        print(f"🔬 开始研究: {topic}")
        print(f"   研究深度: {depth}")
        print("="*60)
        
        self.current_topic = topic
        start_time = time.time()
        
        # Step 1: 搜索相关资料
        print("\n📡 Step 1: 搜索相关资料...")
        num_results = Config.DETAILED_SEARCH_RESULTS if depth == "detailed" else Config.DEFAULT_SEARCH_RESULTS
        search_results = self.browser.search(topic, num_results=num_results)
        
        if not search_results:
            return {
                "success": False,
                "topic": topic,
                "error": "搜索没有返回结果"
            }
        
        # Step 2: 抓取文章内容
        print(f"\n📄 Step 2: 抓取文章内容 (最多 {len(search_results)} 篇)...")
        self.articles_collected = self.browser.fetch_multiple(search_results, max_count=5)
        
        if not self.articles_collected:
            return {
                "success": False,
                "topic": topic,
                "error": "没有成功抓取到任何文章"
            }
        
        # Step 3: 保存到记忆库
        if save_to_memory:
            print("\n💾 Step 3: 保存到记忆库...")
            memory_ids = self.memory.add_memories(self.articles_collected)
            self.stats["articles_stored"] = len(memory_ids)
        else:
            print("\n⏭️ Step 3: 跳过保存（save_to_memory=False）")
        
        # Step 4: 生成研究报告
        print("\n📊 Step 4: 生成研究报告...")
        self.research_report = self._synthesize_report(topic, self.articles_collected)
        
        elapsed = time.time() - start_time
        self.stats["research_count"] += 1
        
        print("\n" + "="*60)
        print("✅ 研究完成！")
        print(f"   用时: {elapsed:.1f}秒")
        print(f"   收集文章: {len(self.articles_collected)}篇")
        print(f"   保存记忆: {self.stats['articles_stored']}条")
        print("="*60)
        
        return {
            "success": True,
            "topic": topic,
            "report": self.research_report,
            "articles": self.articles_collected,
            "elapsed_time": elapsed
        }
    
    def query(self, question: str) -> str:
        """
        基于记忆回答问题（RAG问答）
        
        Args:
            question: 用户问题
        
        Returns:
            回答文本
        """
        print("\n" + "-"*40)
        print(f"❓ 问题: {question}")
        print("-"*40)
        
        self.stats["query_count"] += 1
        
        # 使用Memory Agent进行RAG问答
        response = self.memory.chat(question)
        
        return response
    
    def _synthesize_report(self, topic: str, articles: List[Dict]) -> Dict:
        """
        综合多篇文章生成研究报告
        
        Args:
            topic: 研究主题
            articles: 文章列表
        
        Returns:
            结构化报告字典
        """
        print("   正在整理和综合研究资料...")
        
        # 简单的报告生成（Demo模式）
        # 真实项目中，这里应该调用LLM来生成报告
        
        # 提取关键信息
        summaries = []
        sources = []
        key_points = []
        
        for art in articles:
            if art.get('summary'):
                summaries.append(art['summary'])
            if art.get('source'):
                sources.append({
                    "title": art.get('title', ''),
                    "source": art.get('source', ''),
                    "url": art.get('url', ''),
                    "date": art.get('date', '')
                })
        
        # 简单的关键词提取（Demo）
        all_text = ' '.join([a.get('content', '') or '' for a in articles])
        words = re.findall(r'\b[A-Za-z]{4,}\b', all_text.lower())
        
        # 简单统计词频
        from collections import Counter
        word_freq = Counter(words)
        # 移除停用词
        stopwords = {'that', 'this', 'with', 'from', 'have', 'been', 'will', 'were', 'they', 'their'}
        filtered = {w: c for w, c in word_freq.items() if w not in stopwords}
        top_words = sorted(filtered.items(), key=lambda x: x[1], reverse=True)[:10]
        
        report = {
            "topic": topic,
            "generated_at": format_timestamp(),
            "article_count": len(articles),
            "sources": sources,
            "summaries": summaries,
            "key_topics": [w for w, c in top_words],
            "overview": self._generate_overview(topic, summaries),
            "sections": self._generate_sections(topic, articles)
        }
        
        return report
    
    def _generate_overview(self, topic: str, summaries: List[str]) -> str:
        """生成概述"""
        return f"""## 研究概述

**主题**: {topic}

通过对{len(summaries)}篇相关资料的分析，我们发现{topic}是当前研究热点，
涉及多个关键技术和发展方向。以下是主要发现的综合总结：

- 资料来源涵盖行业报告、学术研究和实践案例
- 技术发展呈现快速迭代的趋势
- 应用场景不断扩展，从通用领域向垂直行业渗透

详见下方详细分析。
"""
    
    def _generate_sections(self, topic: str, articles: List[Dict]) -> List[Dict]:
        """生成报告章节"""
        sections = []
        
        # 根据文章内容，提取不同的主题
        topics_seen = set()
        
        for art in articles:
            content = art.get('content', '') or art.get('summary', '')
            
            # 简单的关键词识别
            if '趋势' in art.get('title', '') or 'trend' in art.get('title', '').lower():
                section = {
                    "title": "📈 发展趋势",
                    "content": content,
                    "source": art.get('source', '')
                }
                sections.append(section)
            elif '应用' in art.get('title', '') or 'case' in art.get('title', '').lower():
                section = {
                    "title": "💼 应用场景",
                    "content": content,
                    "source": art.get('source', '')
                }
                sections.append(section)
            elif '技术' in art.get('title', '') or 'tech' in art.get('title', '').lower():
                section = {
                    "title": "🔧 关键技术",
                    "content": content,
                    "source": art.get('source', '')
                }
                sections.append(section)
            elif '挑战' in art.get('title', '') or 'ethics' in art.get('title', '').lower():
                section = {
                    "title": "⚠️ 挑战与伦理",
                    "content": content,
                    "source": art.get('source', '')
                }
                sections.append(section)
        
        # 如果没有匹配到，返回默认章节
        if not sections:
            for art in articles[:3]:
                sections.append({
                    "title": f"📄 {truncate_text(art.get('title', 'Unknown'), 30)}",
                    "content": art.get('content', '') or art.get('summary', ''),
                    "source": art.get('source', '')
                })
        
        return sections
    
    def get_report_text(self) -> str:
        """
        获取当前研究报告的文本格式
        
        Returns:
            格式化的报告文本
        """
        if not self.research_report:
            return "还没有生成研究报告，请先调用 research() 方法。"
        
        report = self.research_report
        
        lines = []
        lines.append("=" * 60)
        lines.append(f"📋 研究报告: {report['topic']}")
        lines.append("=" * 60)
        lines.append(f"生成时间: {report['generated_at']}")
        lines.append(f"参考资料: {report['article_count']}篇")
        lines.append("")
        
        lines.append(report['overview'])
        lines.append("")
        
        lines.append("## 详细分析")
        lines.append("")
        
        for section in report.get('sections', []):
            lines.append(f"### {section['title']}")
            lines.append("")
            lines.append(truncate_text(section['content'], 500))
            lines.append(f"\n_来源: {section['source']}_")
            lines.append("")
        
        lines.append("-" * 60)
        lines.append("## 参考来源")
        lines.append("")
        
        for i, src in enumerate(report.get('sources', []), 1):
            lines.append(f"{i}. [{src['title']}]({src['url']})")
            lines.append(f"   来源: {src['source']} | 日期: {src['date']}")
        
        lines.append("=" * 60)
        
        return '\n'.join(lines)
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        memory_stats = self.memory.get_stats()
        return {
            **self.stats,
            "memory_mode": memory_stats['mode'],
            "total_memories": memory_stats['total_memories']
        }
    
    def reset(self):
        """重置研究助手（清空当前研究）"""
        self.current_topic = None
        self.research_report = None
        self.articles_collected = []
        self.memory.clear_all()
        self.stats = {
            "research_count": 0,
            "query_count": 0,
            "articles_stored": 0
        }
        print("🔄 研究助手已重置")
    
    def close(self):
        """关闭研究助手"""
        self.browser.close()
        print("🔒 研究助手已关闭")


# ============================================================
# 第六部分：演示程序
# ============================================================

def demo_research_flow():
    """
    演示完整的研究流程
    """
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          🏆 Day 14: 研究助手完整演示                      ║
    ║                                                          ║
    ║  这个演示将展示：                                        ║
    ║  1. 研究助手如何搜索和抓取资料                          ║
    ║  2. 如何将资料保存到记忆库                              ║
    ║  3. 如何基于记忆回答跟进问题                            ║
    ║  4. 如何生成结构化的研究报告                            ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # 创建研究助手实例
    assistant = ResearchAssistant(demo_mode=True)
    
    # 执行研究
    print("\n" + "="*60)
    print("📌 演示1: 执行研究任务")
    print("="*60)
    
    result = assistant.research(
        topic="AI Agent的发展趋势和应用",
        depth="basic"
    )
    
    if result['success']:
        print("\n📄 研究报告预览:")
        print("-"*40)
        print(truncate_text(assistant.get_report_text(), 800))
    
    # 询问跟进问题
    print("\n" + "="*60)
    print("📌 演示2: RAG问答")
    print("="*60)
    
    questions = [
        "AI Agent目前有哪些主要的应用领域？",
        "构建AI Agent需要哪些核心技术？",
        "AI Agent面临哪些安全和伦理挑战？"
    ]
    
    for q in questions:
        response = assistant.query(q)
        print(f"\n回答:\n{response}")
        print("-"*40)
    
    # 显示统计
    print("\n📊 研究助手统计:")
    stats = assistant.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # 关闭
    assistant.close()
    
    return assistant


def demo_query_only():
    """
    演示只进行RAG问答（不执行完整研究）
    """
    print("\n" + "="*60)
    print("📌 演示3: 直接RAG问答")
    print("="*60)
    
    assistant = ResearchAssistant(demo_mode=True)
    
    # 先添加一些预设记忆（模拟之前研究过）
    print("\n📚 添加预设研究资料...")
    preset_articles = [
        {
            "title": "Python Web开发指南",
            "content": "Python Web开发主要包括Flask和Django两大框架。Flask适合小型项目，Django适合大型项目。",
            "source": "编程教程",
            "url": "https://example.com/python-web"
        },
        {
            "title": "React vs Vue对比",
            "content": "React由Facebook开发，使用JSX语法。Vue由尤雨溪开发，更容易上手。两者都是流行的前端框架。",
            "source": "前端观察",
            "url": "https://example.com/react-vs-vue"
        }
    ]
    
    assistant.memory.add_memories(preset_articles)
    
    # 问答
    questions = [
        "Python Web开发用什么框架好？",
        "前端框架React和Vue有什么区别？"
    ]
    
    for q in questions:
        response = assistant.query(q)
        print(f"\n问题: {q}")
        print(f"回答: {response}")
        print("-"*30)
    
    assistant.close()


# ============================================================
# 主程序入口
# ============================================================

if __name__ == "__main__":
    # 运行演示
    demo_research_flow()
    demo_query_only()
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("""
    研究助手关键要点：
    
    1. 架构设计：
       ResearchAssistant = Tool Agent（编排层）
       ├── BrowserAgent（搜索+抓取）
       └── MemoryAgent（存储+检索+RAG）
    
    2. 工作流程：
       研究主题 → 搜索 → 抓取 → 存储 → 生成报告
    
    3. 核心能力：
       - research(): 完整研究流程
       - query(): 基于记忆的RAG问答
       - get_report_text(): 获取格式化报告
    
    4. 扩展方向：
       - 接入更多数据源（arXiv、Wikipedia等）
       - 支持PDF/文档解析
       - 多语言研究
       - 自动图表生成
    
    下一节预告：Week 3我们将学习Agent的自主规划能力！
    """)
