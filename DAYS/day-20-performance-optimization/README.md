# Day 20: 性能优化 — 跑得更快、更稳

## 🎯 今日目标

你的应用已经上线了！但这只是开始。今天我们将学习如何让 AI Agent **跑得更快、更稳、更省**。

**今日任务：**
1. 分析性能瓶颈（Profiling）
2. 优化 Token 使用（成本控制）
3. 实现缓存策略
4. 提升并发处理能力
5. 监控关键指标

---

## ⚡ 性能瓶颈分析

### 什么是 Profiling？

Profiling = 测量程序性能，找出瓶颈

```
性能问题诊断：
┌─────────────────────────────────────┐
│  慢 = 等待什么？                      │
│                                     │
│  ├─ CPU 密集？  → 算法优化/缓存        │
│  ├─ I/O 密集？  → 异步/批量            │
│  ├─ 网络延迟？  → 减少请求/重试策略     │
│  └─ 外部 API？  → 缓存/限流           │
└─────────────────────────────────────┘
```

### Python Profiling 工具

#### 1. cProfile（标准库）

```python
import cProfile
import pstats
import io

def my_function():
    # 要分析的代码
    result = heavy_computation()
    return result

# Profiling
pr = cProfile.Profile()
pr.enable()

result = my_function()

pr.disable()

# 输出统计
s = io.StringIO()
ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
ps.print_stats(20)  # 前20行
print(s.getvalue())
```

#### 2. py-spy（火焰图）

```bash
# 安装
pip install py-spy

# 记录
py-spy record -o profile.svg -- python my_app.py

# 或者实时查看
py-spy top -- python my_app.py
```

#### 3. line_profiler（行级分析）

```bash
pip install line_profiler

# 在函数上加装饰器
@profile
def slow_function():
    # ...
    pass
```

### AI Agent 性能分析重点

| 环节 | 可能问题 | 解决方案 |
|------|---------|---------|
| LLM 调用 | Token 过多 | 压缩 Prompt、缓存响应 |
| 向量检索 | 检索慢 | 优化索引、限制结果数 |
| API 响应 | 超时 | 异步处理、限流 |
| 知识库 | 太大 | 分片、增量加载 |

---

## 💰 Token成本优化

### Token 计费原理

大多数 LLM API 按 Token 计费：
- 输入 Token + 输出 Token = 费用
- 中文 Token 计算比英文复杂（1中文 ≈ 2-3 Token）

### 优化策略

#### 1. 提示词压缩

```python
# ❌ 冗长 Prompt（浪费 Token）
SYSTEM_PROMPT = """
你是一个客服助手。你应该礼貌、专业地回答用户的问题。
你需要从知识库中检索相关信息，并结合对话历史来回答。
请确保回答准确、全面、有帮助。不要编造信息。
"""

# ✓ 精简 Prompt（节省 50%+ Token）
SYSTEM_PROMPT = "你是一个客服助手。根据知识库回答用户问题。"
```

#### 2. 历史截断策略

```python
class DialogueManager:
    """对话管理器 - 带 Token 控制"""
    
    MAX_TOKENS = 4096  # 最大上下文
    RESERVE_TOKENS = 512  # 保留给回复
    
    def __init__(self):
        self.messages = []
    
    def should_summarize(self) -> bool:
        """检查是否需要摘要"""
        total_tokens = self._estimate_tokens()
        return total_tokens > self.MAX_TOKENS - self.RESERVE_TOKENS
    
    def _estimate_tokens(self) -> int:
        """估算 Token 数量（简化）"""
        return sum(len(m.content) // 4 for m in self.messages)  # 粗略估算
    
    def get_context(self) -> str:
        """获取上下文（自动截断）"""
        if self.should_summarize():
            # 保留最近消息
            recent = self.messages[-6:]
            older = self.messages[:-6]
            
            # 摘要旧消息
            summary = self._summarize(older)
            
            return f"[早期对话摘要: {summary}]\n" + "\n".join(
                f"{m.role}: {m.content}" for m in recent
            )
        
        return "\n".join(
            f"{m.role}: {m.content}" for m in self.messages
        )
```

#### 3. RAG 检索优化

```python
# ❌ 检索太多文档（浪费 Token）
results = vector_store.search(query, top_k=10)

# ✓ 合理限制（通常 3-5 个足够）
results = vector_store.search(query, top_k=3)

# ✓ 只传递相关部分
relevant_chunks = []
for doc in results:
    # 只取与查询最相关的片段
    relevant = extract_relevant_section(doc, query)
    relevant_chunks.append(relevant)
```

#### 4. 缓存相同查询

```python
import hashlib
import json

class ResponseCache:
    """LLM 响应缓存"""
    
    def __init__(self, redis_client=None, ttl: int = 3600):
        self.cache = {}  # 或使用 Redis
        self.ttl = ttl
    
    def _hash(self, prompt: str) -> str:
        return hashlib.sha256(prompt.encode()).hexdigest()
    
    def get(self, prompt: str) -> str:
        key = self._hash(prompt)
        if key in self.cache:
            return self.cache[key]
        return None
    
    def set(self, prompt: str, response: str):
        key = self._hash(prompt)
        self.cache[key] = response
    
    def cached_generate(self, llm, prompt: str) -> str:
        """带缓存的生成"""
        cached = self.get(prompt)
        if cached:
            return cached
        
        response = llm.generate(prompt)
        self.set(prompt, response)
        return response
```

---

## 🔁 缓存策略

### 缓存分层

```
┌─────────────────────────────────────┐
│         L1: 内存缓存                  │
│    (LRU, 毫秒级, 小容量 100-1000)     │
├─────────────────────────────────────┤
│         L2: Redis 缓存               │
│    (毫秒-秒级, 中容量 10000+)         │
├─────────────────────────────────────┤
│         L3: 持久化存储                │
│    (秒-分钟级, 大容量 无限制)          │
└─────────────────────────────────────┘
```

### LRU Cache 实现

```python
from functools import lru_cache
from collections import OrderedDict

class LRUCache:
    """简单的 LRU 缓存"""
    
    def __init__(self, capacity: int = 100):
        self.capacity = capacity
        self.cache = OrderedDict()
    
    def get(self, key: str) -> any:
        if key not in self.cache:
            return None
        
        # 移到末尾（最近使用）
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def put(self, key: str, value: any):
        if key in self.cache:
            self.cache.move_to_end(key)
        
        self.cache[key] = value
        
        if len(self.cache) > self.capacity:
            # 移除最旧的
            self.cache.popitem(last=False)
    
    def clear(self):
        self.cache.clear()
```

### Redis 缓存配置

```python
import redis
import json
from typing import Optional

class RedisCache:
    """Redis 缓存"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379):
        self.redis = redis.Redis(
            host=host,
            port=port,
            decode_responses=True
        )
    
    def get(self, key: str) -> Optional[dict]:
        data = self.redis.get(key)
        if data:
            return json.loads(data)
        return None
    
    def set(self, key: str, value: dict, ttl: int = 3600):
        self.redis.setex(
            key,
            ttl,
            json.dumps(value)
        )
    
    def delete(self, key: str):
        self.redis.delete(key)
    
    def clear_pattern(self, pattern: str):
        """清除匹配的所有键"""
        keys = self.redis.keys(pattern)
        if keys:
            self.redis.delete(*keys)
```

---

## 🔀 并发处理

### Async/Await 基础

```python
import asyncio
import httpx

async def call_llm_api(prompt: str) -> str:
    """异步调用 LLM API"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": prompt}]
            }
        )
        return response.json()["choices"][0]["message"]["content"]

async def process_multiple_queries(queries: list) -> list:
    """并发处理多个查询"""
    tasks = [call_llm_api(q) for q in queries]
    results = await asyncio.gather(*tasks)
    return results
```

### 并发限制（Semaphore）

```python
import asyncio

async def bounded_process(items: list, max_concurrent: int = 5):
    """限制并发数的处理"""
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_one(item):
        async with semaphore:
            # 处理逻辑
            return await process_item(item)
    
    tasks = [process_one(item) for item in items]
    return await asyncio.gather(*tasks)
```

### 批量处理优化

```python
# ❌ 逐个处理（慢）
for document in documents:
    result = process(document)
    results.append(result)

# ✓ 批量处理（快）
BATCH_SIZE = 100
for i in range(0, len(documents), BATCH_SIZE):
    batch = documents[i:i + BATCH_SIZE]
    results.extend(process_batch(batch))
```

---

## 📉 监控关键指标

### 必须监控的指标

| 指标 | 含义 | 告警阈值 |
|------|------|---------|
| Latency P99 | 99%请求的响应时间 | > 5s |
| Error Rate | 错误率 | > 5% |
| Token/min | Token 消耗速率 | > 预算80% |
| Queue Length | 待处理请求 | > 100 |
| Memory Usage | 内存使用 | > 80% |

### Prometheus 指标定义

```python
from prometheus_client import Counter, Histogram, Gauge

# 计数器
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

# 直方图
REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['endpoint'],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

# 仪表
TOKEN_USAGE = Gauge(
    'llm_token_usage_current',
    'Current token usage'
)

# 使用示例
@REQUEST_LATENCY.time()
def handle_request():
    # 处理请求
    REQUEST_COUNT.labels(method='POST', endpoint='/chat', status='200').inc()
    pass
```

### 日志结构化

```python
import logging
import json
from datetime import datetime

class StructuredFormatter(logging.Formatter):
    """JSON 格式日志"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        if hasattr(record, 'latency'):
            log_data['latency_ms'] = record.latency
        
        if hasattr(record, 'session_id'):
            log_data['session_id'] = record.session_id
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

# 使用
logger = logging.getLogger("ai_agent")
handler = logging.StreamHandler()
handler.setFormatter(StructuredFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

---

## 🐛 性能优化常见误区

### 1. 过早优化

```
❌ "我要让这个函数快 100 倍！"
✅ "这个功能够用吗？先把功能做好。"
```

### 2. 微优化陷阱

```python
# ❌ 微优化，意义不大
for i in range(len(items)):
    x = items[i]

# ✓ 正确做法
for item in items:
    x = item
```

### 3. 忽视复杂度

```python
# ❌ O(n²) 算法
for i in items:
    for j in items:
        if i == j:
            match(i)

# ✓ O(n) 算法
item_set = set(items)
```

### 4. 不做 Benchmark

```python
# ❌ 凭感觉优化
result = sorted(data)  # 真的更快吗？

# ✓ 用数据说话
import timeit
print(timeit.timeit(lambda: sorted(data), number=1000))
```

---

## ✅ 验收标准

完成 Day 20 的标志是：

1. **性能瓶颈已识别**：知道最慢的环节在哪
2. **Token 优化已实施**：Prompt 精简、历史截断
3. **缓存已实现**：LRU 或 Redis 缓存
4. **并发能力已提升**：Async 处理
5. **监控已配置**：关键指标可观测

### 自检清单

```
□ Profiling 分析完成
□ Token 消耗降低 (>30%)
□ 缓存命中率 >50%
□ P99 延迟 <3s
□ 错误率 <1%
□ 监控仪表板可查看
□ 日志结构化完整
□ 无明显性能瓶颈
```

---

## 🚀 今日作业

1. **必做**：分析应用性能瓶颈
2. **必做**：实现 Token 优化（Prompt 压缩）
3. **必做**：添加缓存层
4. **必做**：配置监控指标
5. **选做**：实现异步并发处理

---

## 📚 扩展阅读

- [Python Performance Tips](https://wiki.python.org/moin/PythonSpeed/PerformanceTips)
- [AsyncIO 指南](https://docs.python.org/3/library/asyncio.html)
- [Prometheus 最佳实践](https://prometheus.io/docs/practices/)
- [LangChain Optimization](https://python.langchain.com/docs/guides/optimization/)

---

**Day 20 完成！**
明天我们将迎来毕业典礼！🎓

---

*课程进度：█████████████████████████████████░░░░░ 95% (20/21)*
