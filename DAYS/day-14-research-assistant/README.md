# 🏆 Day 14: 中场项目 — 研究助手

---

## 🎯 今日目标

经过11天的学习，我们已经掌握了：

- **Tool Agent**（Day 7-8）：Agent调用外部工具的能力
- **Memory Agent**（Day 11）：Agent的记忆存储和检索（RAG）
- **Browser Agent**（Day 12-13）：Agent访问网页、提取信息、自动操作

今天，我们将这三大核心能力**组合起来**，构建一个真正的**研究助手（Research Assistant）**！

```
┌────────────────────────────────────────────────────────────────┐
│                     🏆 研究助手系统架构                          │
│                                                                │
│                        用户输入主题                             │
│                            ↓                                   │
│              ┌────────────────────────────────┐               │
│              │      🔧 Tool Agent (编排层)      │               │
│              │  协调 BrowserAgent + MemoryAgent │               │
│              └────────────────────────────────┘               │
│                      ↓              ↓                          │
│            ┌─────────────┐  ┌─────────────┐                  │
│            │ 🌐 Browser  │  │ 🧠 Memory   │                  │
│            │   Agent     │  │   Agent     │                  │
│            │             │  │             │                  │
│            │ - 搜索网页   │  │ - 存储资料  │                  │
│            │ - 抓取内容   │  │ - 检索记忆  │                  │
│            │ - 信息提取   │  │ - RAG问答   │                  │
│            └─────────────┘  └─────────────┘                  │
│                            ↓                                   │
│                    📊 研究结果输出                             │
└────────────────────────────────────────────────────────────────┘
```

---

## 💡 理论讲解

### 🎯 研究助手应该做什么？

一个合格的研究助手应该能够：

1. **理解研究主题**：理解用户想研究什么
2. **搜集资料**：从互联网搜索和抓取相关信息
3. **整理归纳**：把搜集到的资料整理成结构化的笔记
4. **记忆积累**：把重要的信息存入记忆库，下次可以直接使用
5. **智能问答**：基于搜集的资料回答用户的跟进问题

**输入输出示例**：
```
输入: "帮我研究一下大语言模型(LLM)的最新发展趋势"
输出:
  1. 📄 搜集了10篇相关文章
  2. 💾 保存了关键信息到记忆库
  3. 📊 整理出以下研究报告:
     - 技术趋势: Transformer架构持续优化、上下文长度不断增加
     - 应用趋势: 从通用向垂直领域渗透
     - 挑战: 算力成本、数据安全、幻觉问题
```

### 🏗️ 系统架构详解

#### 1. Tool Agent（编排层）

```python
class ResearchAssistant:
    """
    研究助手 = Tool Agent的大脑
    
    Tool Agent负责：
    1. 理解用户的意图（"研究"还是"查询"）
    2. 决定调用哪些工具
    3. 编排执行顺序
    4. 整合工具返回的结果
    """
    
    def research(self, topic):
        # 1. 搜索相关资料
        search_results = self.browser.search(topic)
        
        # 2. 抓取每篇文章的内容
        articles = []
        for result in search_results:
            content = self.browser.fetch_and_extract(result['url'])
            articles.append(content)
        
        # 3. 保存到记忆库
        self.memory.add_memories(articles)
        
        # 4. 生成研究报告
        return self.synthesize(articles)
    
    def query(self, question):
        # 直接检索记忆，用RAG方式回答
        return self.memory.chat(question)
```

#### 2. Browser Agent（执行层 - 搜索和抓取）

```python
class BrowserAgent:
    """
    浏览器Agent负责：
    1. 搜索：在搜索引擎中查找相关网页
    2. 抓取：获取网页的HTML内容
    3. 提取：从HTML中提取有用的信息
    """
    
    def search(self, query, num_results=5):
        """搜索互联网"""
        # 调用搜索引擎API或模拟搜索
        return search_results
    
    def fetch_and_extract(self, url):
        """抓取网页并提取主要内容"""
        html = self.fetch_page(url)
        content = self.extract_article(html)
        return content
```

#### 3. Memory Agent（执行层 - 记忆存储）

```python
class MemoryAgent:
    """
    记忆Agent负责：
    1. 存储：把研究资料存入向量数据库
    2. 检索：根据语义相似度检索相关记忆
    3. RAG：把检索结果注入Prompt，让LLM基于记忆回答
    """
    
    def add_memories(self, articles):
        """批量添加研究资料"""
        for article in articles:
            self.add_memory(
                text=article['content'],
                metadata={'source': article['url'], 'topic': article['topic']}
            )
    
    def chat(self, question):
        """基于记忆的对话"""
        relevant = self.retrieve(question)
        prompt = self._build_prompt(question, relevant)
        return self._generate(prompt)
```

### 🔄 协作流程详解

```
用户: "帮我研究一下AI Agent的发展趋势"

Step 1: 意图识别 (Tool Agent)
├─ 分析: 用户想要"研究"，不是简单的"问答"
└─ 决策: 需要启动完整的研究流程

Step 2: 搜索阶段 (Browser Agent)
├─ 搜索1: "AI Agent最新发展 2024"
├─ 搜索2: "AI Agent技术趋势"
└─ 搜索3: "AI Agent应用案例"
   返回: 10个搜索结果

Step 3: 抓取阶段 (Browser Agent)
├─ 抓取URL1 → 提取文章内容
├─ 抓取URL2 → 提取文章内容
└─ ... (重复直到达到目标数量)
   返回: 10篇文章内容

Step 4: 存储阶段 (Memory Agent)
├─ 存储文章1的摘要到向量数据库
├─ 存储文章2的摘要到向量数据库
└─ ...
   返回: 存储确认

Step 5: 整理阶段 (Tool Agent)
├─ 识别重复内容 → 去重
├─ 提取关键信息 → 提取实体、趋势、观点
└─ 组织结构 → 按主题分类

Step 6: 输出阶段 (Tool Agent)
└─ 生成结构化研究报告
   返回: 完整的研究报告

用户跟进问题: "AI Agent目前在哪些领域应用最广？"
├─ 检索记忆 (Memory Agent)
│  └─ 找到相关记忆: "AI Agent应用案例"
├─ RAG问答 (Memory Agent)
└─ 返回: 基于记忆的回答
```

---

## 💻 完整代码实现

### 项目结构

```
research_assistant/
├── app.py              # 主程序入口
├── agents/
│   ├── __init__.py
│   ├── browser_agent.py    # Browser Agent实现
│   ├── memory_agent.py     # Memory Agent实现
│   └── research_agent.py   # 研究助手（组合）
├── config.py           # 配置文件
├── requirements.txt    # 依赖列表
└── data/               # 数据存储目录
    ├── chromadb/       # 向量数据库
    └── cache/          # 缓存目录
```

### 完整代码请见 `code.py`

---

## 🔧 核心模块实现

### 1. Browser Agent模块

```python
class BrowserAgent:
    """浏览器Agent - 负责搜索和抓取"""
    
    def __init__(self):
        self.session = None
        self.search_engine = "duckduckgo"  # 或 "google"
    
    def search(self, query, num_results=5):
        """
        搜索互联网，返回相关网页列表
        """
        # 实际项目中，这里调用搜索引擎API
        # 这里用Demo数据演示
        return [
            {
                "title": f"关于'{query}'的研究报告",
                "url": "https://example.com/article1",
                "snippet": "这是相关内容的摘要..."
            },
            # ...
        ]
    
    def fetch_and_extract(self, url):
        """
        抓取网页并提取主要内容
        """
        # 获取HTML → 解析 → 提取正文
        html = self.fetch_page(url)
        article = self.extract_article(html)
        return article
```

### 2. Memory Agent模块

```python
class MemoryAgent:
    """记忆Agent - 负责存储和检索"""
    
    def __init__(self, db_path="./data/chromadb"):
        self.db_path = db_path
        self.collection = self._init_chromadb()
    
    def add_memory(self, text, metadata=None):
        """添加一条记忆"""
        # 文本 → 向量化 → 存入ChromaDB
        pass
    
    def retrieve(self, query, top_k=5):
        """检索相关记忆"""
        # 查询文本 → 向量化 → 相似度搜索 → 返回Top-K
        pass
    
    def chat(self, question):
        """基于记忆的对话"""
        # 1. 检索相关记忆
        # 2. 构建增强Prompt
        # 3. 调用LLM生成回答
        pass
```

### 3. Research Agent（组合）

```python
class ResearchAgent:
    """研究助手 - 组合BrowserAgent和MemoryAgent"""
    
    def __init__(self):
        self.browser = BrowserAgent()
        self.memory = MemoryAgent()
        self.tool_agent = ToolAgent()
    
    def research(self, topic, depth="basic"):
        """
        执行完整的研究流程
        
        Args:
            topic: 研究主题
            depth: 研究深度 "basic" / "detailed"
        """
        # 1. 搜索相关资料
        search_results = self.browser.search(topic, num_results=10 if depth == "detailed" else 5)
        
        # 2. 抓取并提取内容
        articles = []
        for result in search_results[:5]:  # 限制抓取数量
            article = self.browser.fetch_and_extract(result['url'])
            articles.append(article)
        
        # 3. 存储到记忆库
        self.memory.add_memories(articles)
        
        # 4. 生成研究报告
        return self._synthesize(articles, topic)
    
    def query(self, question):
        """
        基于记忆回答问题（RAG）
        """
        return self.memory.chat(question)
```

---

## 📊 评估研究结果质量

### 自动评估维度

1. **召回率 (Recall)**：找到了多少相关信息
2. **准确性 (Precision)**：找到的信息是否准确
3. **时效性 (Freshness)**：信息是否是最新的
4. **完整性 (Completeness)**：报告是否全面

### 人工评估问题清单

- [ ] 报告内容是否与研究主题相关？
- [ ] 是否包含了足够的信息来源？
- [ ] 信息是否有逻辑错误或过时内容？
- [ ] 结构是否清晰易读？
- [ ] 是否有数据支撑论点？

---

## 🐛 调试技巧

### 各组件独立测试

```python
# 测试BrowserAgent
browser = BrowserAgent()
results = browser.search("AI Agent")
print(results)

# 测试MemoryAgent
memory = MemoryAgent()
memory.add_memory("测试记忆", metadata={"source": "test"})
results = memory.retrieve("测试")
print(results)

# 测试ResearchAgent
assistant = ResearchAgent()
report = assistant.research("AI Agent")
print(report)
```

### 日志分析

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.info("开始研究...")
logger.debug(f"搜索词: {topic}")
logger.debug(f"找到 {len(results)} 个结果")
```

### 常见问题排查

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 搜索返回空 | 网络问题/API限制 | 检查网络，添加重试 |
| 抓取失败 | 反爬虫/JS渲染 | 换用Playwright |
| 检索不准确 | embedding模型问题 | 换用更好的模型 |
| LLM回答错误 | 记忆不足/检索偏差 | 调整top_k，增加记忆 |

---

## 🐛 常见坑

### 🔴 坑1：组件串联时数据格式不一致

**问题描述**：
BrowserAgent返回的原始HTML片段无法直接被MemoryAgent的embedding函数处理，或者MemoryAgent返回的检索结果格式与ToolAgent期望的格式不匹配。

**症状**：
```
AttributeError: 'NoneType' object has no attribute 'text'
TypeError: string indices must be integers
```

**解决方案**：
```python
class ResearchAssistant:
    def __init__(self):
        self.browser = BrowserAgent()
        self.memory = MemoryAgent()
        self.tool = ToolAgent()
    
    def _normalize_content(self, raw_content) -> str:
        """统一各组件之间的数据格式"""
        if raw_content is None:
            return ""
        if isinstance(raw_content, dict):
            return raw_content.get('text', raw_content.get('content', ''))
        if isinstance(raw_content, list):
            return '\n'.join(self._normalize_content(item) for item in raw_content)
        return str(raw_content)
    
    def research(self, topic):
        # BrowserAgent可能返回各种格式
        raw_results = self.browser.search_and_fetch(topic)
        
        # 标准化后再传给MemoryAgent
        normalized = self._normalize_content(raw_results)
        self.memory.add_memories(normalized)
```

### 🔴 坑2：向量数据库内存膨胀

**问题描述**：
研究过程中抓取了大量网页，导致ChromaDB的向量数据膨胀，耗尽内存。

**症状**：
```
Killed (进程被OOM Killer终止)
du -sh ./chroma_data  # 数据目录达到几十GB
```

**解决方案**：
```python
class MemoryAgent:
    def __init__(self, max_memories: int = 1000):
        self.max_memories = max_memories
        self.client = chromadb.PersistentClient(path="./chroma_data")
        self.collection = self.client.get_or_create_collection(...)
    
    def add_memories(self, contents: List[str]):
        # 内存保护：超过上限时清理旧记忆
        count = self.collection.count()
        if count + len(contents) > self.max_memories:
            # 删除最旧的记忆（按ID排序，假设ID包含时间戳）
            self._evict_old_memories(count + len(contents) - self.max_memories)
        
        # 批量添加（降低API调用频率）
        for chunk in self._chunked(contents, 100):
            self.collection.add(...)

    def _evict_old_memories(self, n: int):
        """删除n条最旧的记忆"""
        existing = self.collection.get()
        if existing['ids']:
            ids_to_delete = existing['ids'][:n]
            self.collection.delete(ids=ids_to_delete)
```

### 🔴 坑3：RAG检索结果为空或严重偏离

**问题描述**：
用户问题明明和研究资料相关，但检索不到任何结果。

**原因**：
- 抓取的网页内容噪音太多（广告、导航栏等）
- Embedding模型不擅长当前语言或领域
- 查询和存储的文本长度差异太大（短查询 vs 长文档）

**解决方案**：
```python
def add_memories_with_cleaning(self, contents: List[str], source_urls: List[str]):
    """清洗后再存储，减少噪音"""
    cleaned = []
    for content, url in zip(contents, source_urls):
        # 移除广告和无关内容
        soup = BeautifulSoup(content, 'lxml')
        
        # 只保留主要文本区域（假设在<main>或.article中）
        main_content = soup.select_one('main, article, .content, #content')
        if main_content:
            content = main_content.get_text(separator='\n', strip=True)
        
        # 限制单条记忆长度（超过2000字符的截断）
        content = content[:2000]
        cleaned.append(content)
    
    # 存储时附带元数据，方便追溯
    self.collection.add(
        documents=cleaned,
        metadatas=[{"source": url} for url in source_urls],
        ids=[f"doc_{i}" for i in range(len(cleaned))]
    )

def retrieve_with_fallback(self, query: str, top_k: int = 5):
    """检索失败时fallback到关键词匹配"""
    results = self.collection.query(query_texts=[query], n_results=top_k)
    
    # 检查是否真的没有结果或距离过大
    if not results['ids'] or not results['ids'][0]:
        return self._keyword_search(query, top_k)  # Fallback
    
    if results['distances'][0][0] > 1.5:  # 阈值可调
        return self._keyword_search(query, top_k)
    
    return results
```

### 🔴 坑4：外部API限流导致中断

**问题描述**：
研究过程中大量调用搜索API或LLM API，触发限流导致任务中断。

**症状**：
```
RateLimitError: Rate limit exceeded for model gpt-3.5-turbo
429 Too Many Requests
```

**解决方案**：
```python
import time
from collections import defaultdict

class RateLimitedResearchAssistant:
    def __init__(self):
        self.call_counts = defaultdict(int)
        self.last_reset = time.time()
        self.limits = {
            'search': (60, 60),    # 60次/60秒
            'llm': (60, 60),      # 60次/60秒
            'embedding': (1000, 60),  # 1000次/60秒
        }
    
    def _check_rate_limit(self, api_name: str) -> bool:
        """检查是否触发了限流"""
        now = time.time()
        # 每分钟重置计数器
        if now - self.last_reset > 60:
            self.call_counts.clear()
            self.last_reset = now
        
        limit, period = self.limits.get(api_name, (1000, 60))
        if self.call_counts[api_name] >= limit:
            sleep_time = period - (now - self.last_reset)
            if sleep_time > 0:
                print(f"API {api_name} 限流，等待 {sleep_time:.1f}秒...")
                time.sleep(sleep_time)
                self.call_counts.clear()
                self.last_reset = time.time()
        
        self.call_counts[api_name] += 1
        return True
    
    def research(self, topic):
        self._check_rate_limit('search')
        # ... 研究逻辑
        self._check_rate_limit('llm')
        # ... LLM调用
```

---

## ✅ 验收标准

完成今天的学习后，你构建的研究助手应该能够：

- [ ] **组合三个Agent**：BrowserAgent + MemoryAgent + ToolAgent协作
- [ ] **完成端到端研究**：输入主题 → 搜索 → 抓取 → 存储 → 输出报告
- [ ] **实现RAG问答**：基于记忆回答用户的跟进问题
- [ ] **处理边界情况**：搜索失败、记忆为空、超时等
- [ ] **输出结构化报告**：包含摘要、关键点、引用来源
- [ ] **可扩展的架构**：便于添加新的数据源和功能
- [ ] **Demo模式运行**：不依赖外部API也能演示核心功能
- [ ] **完整的错误处理**：每个组件都有fallback机制
- [ ] **研究助手能够完成从主题到完整报告的全流程**，端到端可用
- [ ] **能够保存研究资料到向量数据库**，支持语义检索
- [ ] **能够根据研究资料回答用户的跟进问题**，基于RAG
- [ ] **实现速率限制保护**，避免API限流中断任务
- [ ] **能够处理大规模研究资料**，不会因内存溢出崩溃

---

## 💡 使用示例

### 完整研究流程演示

```python
from research_assistant import ResearchAssistant

# 初始化（使用Demo模式，不需要API Key）
assistant = ResearchAssistant(demo_mode=True)

# 第一步：研究一个主题
print("=" * 60)
print("开始研究：人工智能在教育领域的应用")
print("=" * 60)
report = assistant.research("人工智能在教育领域的应用")

print("\n📄 生成的研究报告：")
print(report)

# 第二步：针对研究内容提问（用RAG）
print("\n" + "=" * 60)
print("用户提问：我可以用AI教育工具做什么？")
print("=" * 60)
answer = assistant.query("我可以用AI教育工具做什么？")
print(f"\n💬 回答：{answer}")

# 第三步：再研究一个相关主题
print("\n" + "=" * 60)
print("继续研究：AI教育工具的优缺点")
print("=" * 60)
followup_report = assistant.research("AI教育工具的优缺点")
print(f"\n📄 补充报告：{followup_report}")

# 查看已存储的研究资料数量
stats = assistant.get_memory_stats()
print(f"\n📊 当前研究资料库统计：")
print(f"   - 已研究主题数：{stats['topic_count']}")
print(f"   - 存储的文档数：{stats['doc_count']}")
```

### 运行输出示例

```
============================================================
开始研究：人工智能在教育领域的应用
============================================================
[BrowserAgent] 搜索关键词：人工智能 教育 应用
[BrowserAgent] 找到 10 个相关结果
[BrowserAgent] 正在抓取第 1/10 个网页...
[BrowserAgent] 正在抓取第 2/10 个网页...
...
[MemoryAgent] 保存 10 篇研究资料到向量数据库
[ToolAgent] 生成研究报告...

📄 生成的研究报告：
# 人工智能在教育领域的应用研究报告

## 摘要
经过对10个来源的分析，AI在教育领域的主要应用包括...

## 关键发现
1. **个性化学习**：AI可以根据学生的学习习惯和水平定制内容...
2. **智能辅导**：AI辅导系统可以24/7回答学生问题...
3. **自动化评估**：AI可以自动批改作业和考试...

## 参考来源
- https://example.com/ai-education-1
- https://example.com/ai-education-2
...

============================================================
用户提问：我可以用AI教育工具做什么？
============================================================
[MemoryAgent] 检索相关记忆...
[RAG] 找到 3 条相关研究资料
[ToolAgent] 基于记忆生成回答...

💬 回答：
根据已保存的研究资料，AI教育工具可以帮助你：
1. 个性化学习 - AI会根据你的学习进度定制内容
2. 24/7答疑 - 随时可以向AI助手提问
3. 练习和测评 - AI自动批改并给出改进建议
...（基于检索到的真实资料）

📊 当前研究资料库统计：
   - 已研究主题数：1
   - 存储的文档数：10
```

---

## 🚀 下一步（扩展方向）

### 短期扩展
1. **添加更多数据源**：接入Wikipedia API、arXiv API等
2. **支持多种文件格式**：PDF、DOCX、PPT等
3. **PDF内容提取**：用PyMuPDF解析论文PDF
4. **定时监控**：定期检查重要主题的更新

### 中期扩展
1. **多语言支持**：支持中文和英文研究资料
2. **图表生成**：自动生成研究数据的可视化图表
3. **引用管理**：自动生成参考文献列表
4. **协作功能**：多人共享研究资料库

### 长期愿景
1. **自动化论文阅读**：上传PDF，自动总结关键发现
2. **对比分析**：自动对比不同观点的研究
3. **假设验证**：基于文献提出新的研究假设
4. **知识图谱**：构建研究主题的知识图谱

---

## 📚 拓展阅读

### 相关技术
- [LangChain](https://python.langchain.com/) - LLM应用开发框架
- [LlamaIndex](https://www.llamaindex.ai/) - 专为RAG设计的框架
- [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT) - 自主Agent框架

### 研究工具
- [Zotero](https://www.zotero.org/) - 文献管理工具
- [Notion AI](https://notion.so/ai) - AI笔记助手
- [Consensus](https://consensus.app/) - AI学术搜索引擎

### 最佳实践
- [RAG系统设计指南](https://arxiv.org/abs/2312.10968) - 论文：RAG系统设计的最佳实践
- [Prompt Engineering Guide](https://www.promptingguide.ai/) - Prompt工程指南

---

**课程里程碑**：恭喜你完成了Week 2的所有课程！你现在拥有了一个完整的研究助手原型。Week 3我们将学习Agent的自主规划能力和多Agent协作系统，让你的Agent更加智能和强大！
