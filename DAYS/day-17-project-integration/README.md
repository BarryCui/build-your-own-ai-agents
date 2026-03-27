# Day 17: 项目整合 — 工具+记忆+浏览器组合

## 🎯 今日目标

经过前两天的开发，各个核心模块已经就绪。今天的任务是将它们整合成一个完整的、可协作的系统。

**今日任务：**
1. 设计模块间的 API 接口
2. 实现数据流和控制流
3. 添加安全机制（输入过滤、输出审核）
4. 设计日志和监控方案
5. 进行集成测试

---

## 🔗 模块集成策略

### 什么是集成？

**集成** = 让多个独立的模块协同工作，形成完整系统

```
Day 15: 项目选择 ──→ Day 16: 模块开发 ──→ Day 17: 模块集成
   方向           单点突破              组合发力
```

### 集成的三种模式

#### 1. 直接调用模式（简单）

```
模块A ──→ 模块B ──→ 模块C
```

```python
# 直接调用
result_a = module_a.process(data)
result_b = module_b.process(result_a)
result_c = module_c.process(result_b)
```

**适用场景：** 顺序执行、无状态模块

#### 2. 事件驱动模式（解耦）

```
模块A ──(event)→ 事件总线 ──(event)→ 模块B
                           │
                           └──(event)→ 模块C
```

```python
class EventBus:
    def __init__(self):
        self.subscribers = {}
    
    def subscribe(self, event_type, handler):
        self.subscribers.setdefault(event_type, []).append(handler)
    
    def publish(self, event_type, data):
        for handler in self.subscribers.get(event_type, []):
            handler(data)

# 使用
event_bus = EventBus()
event_bus.subscribe("user.message", handle_message)
event_bus.publish("user.message", {"text": "Hello"})
```

**适用场景：** 多模块并行、异步处理

#### 3. 依赖注入模式（可测试）

```python
class Agent:
    def __init__(self, kb: KnowledgeBase, llm: LLMInterface):
        # 通过构造函数注入依赖
        self.kb = kb
        self.llm = llm
```

**适用场景：** 需要 Mock 测试、灵活替换实现

### API 接口设计

**RESTful API 设计原则：**

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /chat | 发送消息 |
| GET | /history/{session_id} | 获取历史 |
| POST | /reset | 重置会话 |
| GET | /health | 健康检查 |

**内部服务接口设计：**

```python
# 知识库接口
class KnowledgeBaseInterface:
    def add_document(self, content: str, metadata: dict) -> Document: ...
    def search(self, query: str, top_k: int) -> List[Document]: ...
    def count(self) -> int: ...

# 对话管理器接口
class DialogueManagerInterface:
    def add_message(self, role: str, content: str) -> Message: ...
    def get_history(self) -> List[dict]: ...
    def get_context(self) -> str: ...
    def clear(self): ...

# RAG 系统接口
class RAGInterface:
    def query(self, question: str) -> dict: ...
    def reset(self): ...
```

### 数据流设计

以**智能客服**为例的数据流：

```
用户输入: "我想退货"
    ↓
[1] 输入验证
    - 长度检查 (< 2000字符)
    - 内容过滤 (去除敏感词)
    - 格式规范化
    ↓
[2] NLU 解析
    - 意图识别: 退货咨询
    - 实体提取: 操作=退货
    ↓
[3] 情感分析
    - 情感判断: neutral (中性)
    ↓
[4] RAG 检索
    - 查询: "退货政策"
    - 检索相关文档
    ↓
[5] 对话管理
    - 添加用户消息到历史
    - 组装上下文
    ↓
[6] LLM 生成
    - 组装 Prompt
    - 调用 LLM API
    ↓
[7] 输出审核
    - 敏感词过滤
    - 格式检查
    ↓
[8] 响应返回
    - 返回答案
    - 保存助手消息
    ↓
最终回复: "根据我们的退货政策..."
```

### 错误传递设计

```python
class AppError(Exception):
    """应用级异常"""
    def __init__(self, code: str, message: str, details: dict = None):
        self.code = code
        self.message = message
        self.details = details or {}

class ErrorHandler:
    """统一错误处理"""
    
    @staticmethod
    def handle(e: Exception) -> dict:
        if isinstance(e, AppError):
            return {
                "error": e.code,
                "message": e.message,
                "details": e.details
            }
        elif isinstance(e, ValueError):
            return {
                "error": "INVALID_INPUT",
                "message": str(e)
            }
        else:
            # 未知错误，记录日志
            logging.error(f"Unexpected error: {e}")
            return {
                "error": "INTERNAL_ERROR",
                "message": "服务器内部错误"
            }
```

---

## 🔒 安全考虑

### 输入过滤

```python
import re

class InputFilter:
    """输入过滤器"""
    
    MAX_LENGTH = 2000
    BLOCKED_PATTERNS = [
        r'SQL注入',  # 检测 SQL 注入
        r'<script>',  # 检测 XSS
        # ... 更多模式
    ]
    
    @classmethod
    def filter(cls, text: str) -> str:
        # 1. 长度检查
        if len(text) > cls.MAX_LENGTH:
            raise AppError("INPUT_TOO_LONG", f"输入超过{cls.MAX_LENGTH}字符")
        
        # 2. 敏感词过滤
        for pattern in cls.BLOCKED_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                raise AppError("SENSITIVE_CONTENT", "输入包含敏感内容")
        
        # 3. 格式规范化
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)  # 合并空格
        
        return text
```

### 输出审核

```python
class OutputAuditor:
    """输出审核器"""
    
    SENSITIVE_KEYWORDS = ["密码", "密钥", "token", "api_key"]
    
    @classmethod
    def audit(cls, text: str) -> str:
        # 1. 检测敏感信息泄露
        for keyword in cls.SENSITIVE_KEYWORDS:
            if keyword.lower() in text.lower():
                # 脱敏处理
                text = text.replace(keyword, "*" * len(keyword))
        
        # 2. 检测幻觉内容
        if "我不知道" in text and "但是" in text:
            # 可能存在编造内容
            logging.warning("Possible hallucination detected")
        
        return text
```

### 速率限制

```python
from functools import wraps
from time import time

class RateLimiter:
    """简单的速率限制器"""
    
    def __init__(self, max_calls: int, window_seconds: int):
        self.max_calls = max_calls
        self.window = window_seconds
        self.calls = {}
    
    def is_allowed(self, key: str) -> bool:
        now = time()
        # 清理过期记录
        self.calls = {k: v for k, v in self.calls.items() 
                      if now - v < self.window}
        
        # 检查限制
        if key in self.calls and self.calls[key] >= self.max_calls:
            return False
        
        # 记录调用
        self.calls[key] = self.calls.get(key, 0) + 1
        return True

# 使用装饰器
rate_limiter = RateLimiter(max_calls=10, window_seconds=60)

def rate_limit(key_func):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = key_func(*args, **kwargs)
            if not rate_limiter.is_allowed(key):
                raise AppError("RATE_LIMIT", "请求过于频繁，请稍后再试")
            return func(*args, **kwargs)
        return wrapper
    return decorator
```

---

## 📊 日志和监控设计

### 日志分层

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/app.log', maxBytes=10*1024*1024, backupCount=5),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# 使用
logger.info("系统启动")
logger.warning("内存使用率较高")
logger.error("API 调用失败", exc_info=True)
```

### 关键监控指标

| 指标 | 说明 | 告警阈值 |
|------|------|---------|
| API 延迟 P99 | 99%请求的响应时间 | > 3s |
| 错误率 | 失败请求占比 | > 5% |
| Token 消耗 | 每小时消耗量 | > 预算80% |
| 队列长度 | 待处理请求数 | > 100 |

### 监控实现

```python
import time
from functools import wraps
from prometheus_client import Counter, Histogram, Gauge

# Prometheus 指标
REQUEST_COUNT = Counter('requests_total', 'Total requests', ['endpoint', 'method'])
REQUEST_LATENCY = Histogram('request_latency_seconds', 'Request latency', ['endpoint'])
ACTIVE_REQUESTS = Gauge('active_requests', 'Active requests')

class Monitor:
    """监控中间件"""
    
    @staticmethod
    def track_request(endpoint: str):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                ACTIVE_REQUESTS.inc()
                start = time.time()
                try:
                    result = func(*args, **kwargs)
                    REQUEST_COUNT.labels(endpoint=endpoint, method='POST').inc()
                    return result
                except Exception as e:
                    REQUEST_COUNT.labels(endpoint=endpoint, method='ERROR').inc()
                    raise
                finally:
                    ACTIVE_REQUESTS.dec()
                    REQUEST_LATENCY.labels(endpoint=endpoint).observe(time.time() - start)
            return wrapper
        return decorator
```

---

## 🧪 集成测试方法

### 什么是集成测试？

**单元测试** → 测试单个模块
**集成测试** → 测试模块间的交互

### 集成测试策略

#### 1. 自顶向下测试

```python
def test_full_conversation_flow():
    """测试完整对话流程"""
    # 1. 初始化完整系统
    agent = build_agent()
    
    # 2. 模拟用户输入
    response = agent.chat("你好")
    
    # 3. 验证最终输出
    assert "你好" in response.answer
    assert response.sentiment is not None
```

#### 2. Mock 外部依赖

```python
from unittest.mock import Mock, patch

def test_rag_with_mocked_llm():
    """使用 Mock LLM 测试 RAG"""
    mock_llm = Mock()
    mock_llm.generate.return_value = "Mock response"
    
    with patch('src.rag.LLM', return_value=mock_llm):
        rag = RAG(llm=mock_llm)
        result = rag.query("test question")
        
        assert result.answer == "Mock response"
        mock_llm.generate.assert_called_once()
```

#### 3. 端到端测试

```python
import requests

def test_api_end_to_end():
    """API 端到端测试"""
    base_url = "http://localhost:8000"
    
    # 1. 健康检查
    resp = requests.get(f"{base_url}/health")
    assert resp.status_code == 200
    
    # 2. 发送消息
    resp = requests.post(f"{base_url}/chat", json={
        "message": "你好",
        "session_id": "test_session"
    })
    assert resp.status_code == 200
    assert "answer" in resp.json()
    
    # 3. 获取历史
    resp = requests.get(f"{base_url}/history/test_session")
    assert len(resp.json()["messages"]) == 2
```

### 测试数据准备

```python
import pytest

@pytest.fixture
def sample_knowledge_base():
    """准备测试用知识库"""
    kb = KnowledgeBase()
    kb.add_document("Python 是一种编程语言")
    kb.add_document("JavaScript 用于网页开发")
    kb.add_document("人工智能是热门技术")
    return kb

@pytest.fixture
def sample_dialogue_manager():
    """准备测试用对话管理器"""
    dm = DialogueManager()
    dm.add_message("user", "Hello")
    dm.add_message("assistant", "Hi there!")
    return dm

def test_with_fixtures(sample_knowledge_base, sample_dialogue_manager):
    """使用 fixture 的测试"""
    # 直接使用准备好的数据
    results = sample_knowledge_base.search("Python")
    assert len(results) == 1
```

---

## 🐛 整合阶段常见问题

### 1. 模块间接口不匹配

**症状：** `AttributeError: 'XXX' object has no attribute 'YYY'`

**原因：** 接口定义和实现不一致

**解决：**
```python
# 定义接口协议
from abc import ABC, abstractmethod

class KBInterface(ABC):
    @abstractmethod
    def search(self, query: str) -> list: pass

# 确保实现类继承接口
class ChromaKB(KBInterface):
    def search(self, query: str) -> list:
        # 实现
        pass
```

### 2. 循环依赖

**症状：** `ImportError: cannot import name 'xxx' from 'yyy'`

**原因：** A 导入 B，B 导入 A

**解决：**
```python
# 方案1: 延迟导入
def func():
    from module_b import ClassB
    return ClassB()

# 方案2: 重构代码结构
# 将共享的类型移到单独的模块
```

### 3. 状态管理混乱

**症状：** 测试通过，但实际运行结果不对

**原因：** 模块有隐藏的全局状态

**解决：**
```python
# 使用依赖注入
class Agent:
    def __init__(self):
        self.state = {}  # 显式状态
    
    def reset(self):
        self.state.clear()  # 提供重置方法
```

### 4. 异步和同步混用

**症状：** `RuntimeError: Event loop is closed`

**原因：** 混用 async/await 和同步代码

**解决：**
```python
# 统一使用 async
async def main():
    result = await async_function()

# 或统一使用同步
result = sync_function()
```

---

## ✅ 验收标准

完成 Day 17 的标志是：

1. **完整数据流打通**：输入 → 各模块处理 → 输出
2. **API 接口就绪**：REST API 可用
3. **安全机制生效**：输入过滤、输出审核、速率限制
4. **日志可用**：关键操作有日志记录
5. **集成测试通过**：端到端流程测试通过

### 自检清单

```
□ 各模块接口定义清晰
□ 数据流完整，无断点
□ 输入过滤生效
□ 输出审核生效
□ 速率限制生效
□ 日志正常输出
□ 关键指标可监控
□ 集成测试通过 (>3个)
□ 错误处理完整
□ 系统可正常启动
```

---

## 🚀 今日作业

1. **必做**：打通完整数据流
2. **必做**：添加输入过滤和输出审核
3. **必做**：实现日志记录
4. **必做**：编写至少 3 个集成测试
5. **选做**：添加 Prometheus 监控

---

## 📚 扩展阅读

- [API 设计最佳实践](https://restfulapi.net/)
- [OAuth 2.0 认证](https://oauth.net/2/)
- [Prometheus 监控入门](https://prometheus.io/docs/introduction/overview/)
- [集成测试策略](https://martinfowler.com/articles/integrationTestDesign.html)

---

**Day 17 完成！**
明天我们将学习如何用 Docker 打包你的应用。🐳

---

*课程进度：██████████████████████████████░░░░░░ 81% (17/21)*
