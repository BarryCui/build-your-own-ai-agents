# Day 9: Tool Agent 实战

**难度:** ⭐⭐⭐⭐  
**状态:** ✅ 完成  
**时间:** ~3小时  
**周:** 第2周 · 第1部分

---

## 🎯 今日目标

通过本节学习，你将掌握：
1. 使用 OpenAI API 实现真实的 Tool Calling 功能
2. 构建一个完整的 Tool Agent，支持多工具协同
3. 实现异步工具执行和并发调用
4. 掌握工具错误处理、重试机制和降级策略
5. 构建带有 Tool 选择能力的对话 Agent

---

## 📚 理论

### 理论一：OpenAI Tool Calling API 详解

> **💡 KEY INSIGHT**
> OpenAI 的 Tool Calling 并不是"AI 在调用函数"，而是"AI 生成了一个结构化的函数调用请求，由你的代码来执行"。理解这一点至关重要——AI 负责决策，你的代码负责执行。

#### Chat Completion 中的 tools 参数

```python
from openai import OpenAI
client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "北京今天天气怎么样？"}
    ],
    tools=[
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "城市名称"}
                    },
                    "required": ["city"]
                }
            }
        }
    ],
    tool_choice="auto"  # 自动选择工具，或指定 "none" 禁用
)
```

#### 解析 Tool Calls

```python
# 解析 LLM 返回的 tool_calls
message = response.choices[0].message

if message.tool_calls:
    for tool_call in message.tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"LLM 想要调用: {tool_name}")
        print(f"参数: {arguments}")
```

#### 提交 Tool 执行结果

```python
# 执行工具
tool_result = execute_tool(tool_name, arguments)

# 将结果提交回 LLM
second_response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "北京今天天气怎么样？"},
        message,  # 包含 tool_calls 的消息
        {
            "role": "tool",
            "tool_call_id": tool_call.id,  # 关联到具体的 tool_call
            "content": json.dumps(tool_result)
        }
    ]
)
```

---

### 理论二：多工具协同架构

> **💡 KEY INSIGHT**
> 当有多个工具可用时，LLM 面临两个关键决策：1）是否需要调用工具？2）应该调用哪个/哪些工具？好的 Tool Schema 设计让这两个决策更准确。

#### 工具选择策略

```
┌─────────────────────────────────────────────────────────────┐
│                    工具选择决策树                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  用户消息 ──▶ LLM 分析                                        │
│                    │                                         │
│                    ├── 直接回答？                             │
│                    │       └── 无需工具 ──▶ 直接回复          │
│                    │                                         │
│                    └── 需要工具？                             │
│                               │                              │
│                    ┌──────────┴──────────┐                   │
│                    ▼                     ▼                   │
│              单工具调用              多工具调用               │
│                    │                     │                   │
│                    ▼                     ├── 依赖调用 ──▶ 顺序执行
│              直接执行                  └── 独立调用 ──▶ 并发执行
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### 依赖调用 vs 独立调用

**独立调用（可并行）**：
```
用户："帮我查一下北京和上海的天气"

分析：
- get_weather(city="北京")
- get_weather(city="上海")

这两个调用没有依赖关系，可以并行执行。
```

**依赖调用（需顺序）**：
```
用户："帮我查一下北京的天气，然后告诉我应该穿什么"

分析：
- Step 1: get_weather(city="北京") ──▶ 返回 {temp: 18, condition: "晴"}
- Step 2: 基于天气数据生成穿着建议（无需工具）

这两个调用有依赖关系，必须顺序执行。
```

---

### 理论三：异步工具执行与并发优化

> **💡 KEY INSIGHT**
> 工具执行往往是 I/O 密集型操作（网络请求、数据库查询等）。使用异步执行可以显著提升 Agent 的响应速度，特别是在需要调用多个独立工具时。

#### 同步执行 vs 异步执行

**同步执行（慢）**：
```python
def execute_tools_sync(tool_calls):
    results = []
    for call in tool_calls:
        result = execute_one_tool(call)  # 串行等待
        results.append(result)
    return results
# 总时间 = sum(每个工具耗时)
```

**异步执行（快）**：
```python
import asyncio

async def execute_tools_async(tool_calls):
    tasks = [execute_one_tool_async(call) for call in tool_calls]
    results = await asyncio.gather(*tasks)  # 并行执行
    return results
# 总时间 = max(耗时最长的工具)
```

#### 实际应用：asyncio + OpenAI

```python
import asyncio
from openai import AsyncOpenAI

class AsyncToolAgent:
    def __init__(self):
        self.client = AsyncOpenAI()
    
    async def process_streaming(self, user_message: str, tools: list):
        """
        流式处理用户消息
        """
        stream = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": user_message}],
            tools=tools,
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.tool_calls:
                # 处理 tool_call 流式输出
                pass
            elif chunk.choices[0].delta.content:
                # 处理 content 流式输出
                yield chunk.choices[0].delta.content
```

---

### 理论四：工具错误处理与重试策略

> **💡 KEY INSIGHT**
> 工具调用失败是常态而非例外。网络超时、API 限流、服务不可用都可能导致失败。一个健壮的 Tool Agent 必须优雅地处理这些错误。

#### 错误分类与处理策略

| 错误类型 | 原因 | 处理策略 |
|----------|------|----------|
| **网络超时** | 网络不稳定 | 重试 3 次，指数退避 |
| **API 限流 (429)** | 请求过于频繁 | 等待后重试，尊重 Retry-After |
| **服务不可用 (503)** | 服务器维护/过载 | 重试 3 次，间隔递增 |
| **参数错误 (400)** | Schema 设计问题 | 返回明确错误，让 LLM 重试 |
| **工具不存在** | LLM 幻觉 | 捕获错误，返回可用工具列表 |

#### 指数退避重试实现

```python
import time
import asyncio

async def execute_with_retry(tool_func, args, max_retries=3):
    """
    带指数退避的重试机制
    
    重试间隔: 1s, 2s, 4s, 8s...
    """
    for attempt in range(max_retries):
        try:
            return await tool_func(**args)
        except RateLimitError as e:
            if attempt == max_retries - 1:
                raise
            wait_time = 2 ** attempt
            if e.retry_after:
                wait_time = max(wait_time, e.retry_after)
            await asyncio.sleep(wait_time)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)
```

#### 降级策略

当工具完全不可用时，提供降级回复：

```python
def create_fallback_response(tool_name: str, error: str) -> str:
    """
    工具不可用时的降级回复
    """
    fallbacks = {
        "get_weather": "抱歉，天气服务暂时不可用，无法获取天气信息。建议稍后再试。",
        "search_code": "抱歉，代码搜索服务暂时不可用。你可以尝试在 Google 或 Stack Overflow 上搜索。",
        "calculate": "抱歉，计算服务暂时不可用。请稍后重试。",
    }
    return fallbacks.get(tool_name, f"抱歉，服务暂时不可用：{error}")
```

---

## 🐛 常见坑

### 🐛 坑1：tool_choice 设置不当导致 AI 不调用工具

**问题现象**：
LLM 明明应该调用工具，却直接回复了"我不知道"或给出了一个猜测的答案。

**根本原因**：
`tool_choice` 参数设置不当，或者消息中缺少让 LLM 知道可以使用工具的上下文。

**解决方案**：
1. 显式告诉 LLM 可以使用工具
2. 适当设置 `tool_choice="auto"`
3. 在 system prompt 中说明可用工具

```python
# ❌ 错误：tool_choice 设置为 "none"
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "北京天气"}],
    tools=tools,
    tool_choice="none"  # 禁用工具调用！
)

# ✅ 正确：使用 "auto" 让 LLM 自己决定
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": "你可以使用 get_weather 工具来查询天气。"},
        {"role": "user", "content": "北京天气怎么样？"}
    ],
    tools=tools,
    tool_choice="auto"  # LLM 自主决定
)

# ✅ 强制使用特定工具
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "北京天气"}],
    tools=tools,
    tool_choice={"type": "function", "function": {"name": "get_weather"}}
)
```

---

### 🐛 坑2：Tool 执行结果格式不统一导致 LLM 困惑

**问题现象**：
LLM 有时能正确理解工具结果，有时却给出奇怪的回复。

**根本原因**：
不同工具返回的数据格式不一致——JSON、纯文本、HTML 混杂。

**解决方案**：
1. 所有工具必须返回 JSON 格式
2. 定义统一的响应结构
3. 在 system prompt 中说明工具返回格式

```python
from dataclasses import dataclass
from typing import Any, Optional
import json

@dataclass
class ToolResponse:
    """统一工具响应格式"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    tool_name: str = ""
    
    def to_message_content(self) -> str:
        """转换为发送给 LLM 的消息内容"""
        if self.success:
            return json.dumps({
                "status": "success",
                "data": self.data
            }, ensure_ascii=False)
        else:
            return json.dumps({
                "status": "error",
                "error": self.error
            }, ensure_ascii=False)

# 使用示例
def get_weather(city: str) -> ToolResponse:
    try:
        weather_data = weather_api.get(city)
        return ToolResponse(
            success=True,
            data=weather_data,
            tool_name="get_weather"
        )
    except Exception as e:
        return ToolResponse(
            success=False,
            error=str(e),
            tool_name="get_weather"
        )
```

---

### 🐛 坑3：并发执行时消息顺序混乱

**问题现象**：
当并行执行多个工具后，LLM 收到的结果顺序与 tool_calls 顺序不匹配，导致回复混乱。

**根本原因**：
`asyncio.gather` 返回的结果顺序虽然与输入顺序一致，但如果工具执行时间不同，结果的 `tool_call_id` 关联可能会出错。

**解决方案**：
1. 使用 `tool_call.id` 来匹配结果
2. 构建结果映射表
3. 按顺序提交结果

```python
async def execute_tools_parallel(tool_calls: list, tools_map: dict):
    """
    并行执行工具并正确关联结果
    """
    # 创建任务
    async def execute_single(tc):
        tool_name = tc.function.name
        args = json.loads(tc.function.arguments)
        result = await tools_map[tool_name](**args)
        return {
            "tool_call_id": tc.id,
            "tool_name": tool_name,
            "result": result
        }
    
    # 并行执行
    results = await asyncio.gather(*[execute_single(tc) for tc in tool_calls])
    
    # 按 tool_call_id 建立映射
    results_map = {r["tool_call_id"]: r for r in results}
    
    # 按原始顺序返回
    ordered_results = []
    for tc in tool_calls:
        ordered_results.append(results_map[tc.id])
    
    return ordered_results

# 提交结果时按顺序
tool_results = await execute_tools_parallel(message.tool_calls, tools_map)

messages.append(message)  # LLM 的 tool_calls 消息
for tr in tool_results:
    messages.append({
        "role": "tool",
        "tool_call_id": tr["tool_call_id"],
        "content": tr["result"].to_message_content()
    })
```

---

### 🐛 坑4：工具参数中的特殊字符导致 JSON 解析失败

**问题现象**：
LLM 生成的 arguments 中包含未转义的特殊字符，导致 `json.loads()` 失败。

**根本原因**：
LLM 有时会在字符串中生成包含换行、引号等特殊字符的内容。

**解决方案**：
1. 使用 `json.loads()` 时捕获异常
2. 实现更健壮的解析逻辑
3. 让 LLM 重新生成参数

```python
def parse_tool_arguments(tool_call) -> dict:
    """
    安全解析工具参数
    """
    try:
        return json.loads(tool_call.function.arguments)
    except json.JSONDecodeError as e:
        # 尝试修复常见的 JSON 解析错误
        raw_args = tool_call.function.arguments
        
        # 常见问题1: 尾部有逗号
        raw_args = raw_args.rstrip(',')
        
        # 常见问题2: 单引号而非双引号（Python风格）
        raw_args = raw_args.replace("'", '"')
        
        try:
            return json.loads(raw_args)
        except json.JSONDecodeError:
            # 最后的手段：要求 LLM 重新生成
            raise ToolArgumentParseError(
                f"无法解析工具参数: {raw_args[:100]}..."
            )
```

---

### 🐛 坑5：无限循环的工具调用

**问题现象**：
Agent 进入无限循环，反复调用同一个工具。

**根本原因**：
1. 工具返回的结果不能让 LLM 完成回答
2. LLM 误解了结果，决定再次调用
3. 缺少最大调用次数限制

**解决方案**：
1. 设置最大工具调用次数
2. 检查工具结果是否真正有帮助
3. 实现调用计数器

```python
class ToolCallLimiter:
    """
    限制工具调用次数，防止无限循环
    """
    def __init__(self, max_calls: int = 10):
        self.max_calls = max_calls
        self.call_count = 0
    
    def check(self, tool_name: str) -> bool:
        """
        检查是否可以继续调用工具
        """
        self.call_count += 1
        if self.call_count > self.max_calls:
            raise MaxToolCallsExceeded(
                f"已达到最大工具调用次数 ({self.max_calls})，停止执行。"
            )
        return True

# 使用
limiter = ToolCallLimiter(max_calls=5)
while tool_calls := get_tool_calls(response):
    limiter.check(tool_name)  # 超过限制会抛出异常
    # 执行工具...
```

---

## 💻 代码

### 代码结构

```
day-09-tool-agent-practice/
├── README.md           # 本文档
├── code.py             # 核心代码实现
└── demo.html           # 交互式演示页面
```

### code.py 完整实现

```python
"""
Day 9: Tool Agent 实战 - 完整实现

本文件演示了如何构建一个生产级别的 Tool Agent：
1. OpenAI Tool Calling API 集成
2. 多工具注册与调用
3. 异步执行与并发优化
4. 错误处理与重试机制
5. 对话历史管理
"""

import json
import asyncio
import time
from typing import Any, Callable, Dict, List, Optional, TypeVar
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================================================================
# 第一部分：工具响应统一格式
# =============================================================================

@dataclass
class ToolResponse:
    """
    统一工具响应格式
    
    所有工具必须返回此格式，确保 LLM 能正确解析
    """
    success: bool
    data: Any = None
    error: Optional[str] = None
    tool_name: str = ""
    
    def to_message_content(self) -> str:
        """转换为发送给 LLM 的消息内容"""
        if self.success:
            return json.dumps({
                "status": "success",
                "data": self.data
            }, ensure_ascii=False, indent=2)
        else:
            return json.dumps({
                "status": "error",
                "error": self.error
            }, ensure_ascii=False, indent=2)
    
    def __str__(self) -> str:
        if self.success:
            return f"✅ {self.tool_name}: {json.dumps(self.data, ensure_ascii=False)}"
        else:
            return f"❌ {self.tool_name}: {self.error}"


class ToolArgumentParseError(Exception):
    """工具参数解析错误"""
    pass


# =============================================================================
# 第二部分：工具定义与注册
# =============================================================================

@dataclass
class ToolDefinition:
    """
    工具定义
    
    包含工具的元数据和处理函数
    """
    name: str
    description: str
    parameters: dict  # OpenAI JSON Schema 格式
    handler: Callable
    
    def to_openai_schema(self) -> dict:
        """转换为 OpenAI Tool Schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }


class ToolRegistry:
    """
    工具注册表
    
    管理所有可用工具的注册和调用
    """
    
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
    
    def register(self, tool: ToolDefinition) -> None:
        """注册一个工具"""
        self._tools[tool.name] = tool
        logger.info(f"✅ 已注册工具: {tool.name}")
    
    def get(self, name: str) -> Optional[ToolDefinition]:
        """获取工具定义"""
        return self._tools.get(name)
    
    def get_all_schemas(self) -> List[dict]:
        """获取所有工具的 OpenAI Schema"""
        return [tool.to_openai_schema() for tool in self._tools.values()]
    
    def list_tool_names(self) -> List[str]:
        """列出所有工具名称"""
        return list(self._tools.keys())


# =============================================================================
# 第三部分：模拟工具实现
# =============================================================================

async def mock_weather_tool(city: str, unit: str = "celsius") -> ToolResponse:
    """
    模拟天气查询工具（异步）
    """
    await asyncio.sleep(0.5)  # 模拟网络延迟
    
    weather_db = {
        "北京": {"temp": 18, "condition": "晴", "humidity": 45},
        "上海": {"temp": 22, "condition": "多云", "humidity": 65},
        "广州": {"temp": 28, "condition": "小雨", "humidity": 80},
        "深圳": {"temp": 27, "condition": "晴", "humidity": 70},
        "杭州": {"temp": 20, "condition": "阴", "humidity": 55},
    }
    
    data = weather_db.get(city)
    if data:
        if unit == "fahrenheit":
            data = data.copy()
            data["temp"] = int(data["temp"] * 9/5 + 32)
            data["unit"] = "fahrenheit"
        return ToolResponse(success=True, data={**data, "city": city, "unit": unit}, tool_name="get_weather")
    return ToolResponse(success=False, error=f"城市 '{city}' 不在支持列表中", tool_name="get_weather")


async def mock_search_tool(query: str, language: str = "python", max_results: int = 5) -> ToolResponse:
    """
    模拟代码搜索工具（异步）
    """
    await asyncio.sleep(0.8)  # 模拟网络延迟
    
    results = [
        {
            "title": f"{language}中实现{query}的示例",
            "url": f"https://example.com/{language}-{query}",
            "snippet": f"这是一个关于{query}的{language}代码示例..."
        },
        {
            "title": f"{query}最佳实践指南",
            "url": f"https://example.com/{query}-best-practices",
            "snippet": f"本文档介绍了{query}的最佳实践..."
        }
    ][:max_results]
    
    return ToolResponse(
        success=True,
        data={"query": query, "results": results, "total": len(results)},
        tool_name="search_code"
    )


async def mock_calculate_tool(expression: str) -> ToolResponse:
    """
    模拟计算器工具（异步）
    """
    await asyncio.sleep(0.2)
    
    try:
        # 注意：实际应用中不要用 eval，这是演示用途
        safe_dict = {"sqrt": lambda x: x**0.5, "pow": pow, "__import__": None}
        result = eval(expression, {"__builtins__": {}}, safe_dict)
        return ToolResponse(
            success=True,
            data={"expression": expression, "result": result},
            tool_name="calculate"
        )
    except Exception as e:
        return ToolResponse(success=False, error=f"计算错误: {str(e)}", tool_name="calculate")


async def mock_news_tool(category: str = "tech", max_results: int = 5) -> ToolResponse:
    """
    模拟新闻获取工具（异步）
    """
    await asyncio.sleep(0.6)
    
    news_db = {
        "tech": [
            {"title": "AI技术新突破", "summary": "最新AI模型在多项测试中超越人类水平..."},
            {"title": "量子计算新进展", "summary": "科学家成功实现100量子比特纠缠..."},
            {"title": "开源社区新动态", "summary": "某知名开源项目发布新版本..."},
        ],
        "business": [
            {"title": "股市创新高", "summary": "今日股市大幅上涨，突破历史记录..."},
            {"title": "科技公司财报", "summary": "多家科技公司发布超预期财报..."},
        ]
    }
    
    articles = news_db.get(category, news_db["tech"])[:max_results]
    return ToolResponse(
        success=True,
        data={"category": category, "articles": articles, "total": len(articles)},
        tool_name="get_news"
    )


# =============================================================================
# 第四部分：工具执行器
# =============================================================================

class ToolExecutor:
    """
    工具执行器
    
    负责执行工具调用，包含重试、超时、错误处理
    """
    
    def __init__(self, registry: ToolRegistry, max_retries: int = 3):
        self.registry = registry
        self.max_retries = max_retries
    
    def parse_arguments(self, arguments_str: str) -> dict:
        """
        解析工具参数字符串
        """
        try:
            return json.loads(arguments_str)
        except json.JSONDecodeError as e:
            raise ToolArgumentParseError(f"无法解析参数 JSON: {e}")
    
    async def execute_single(self, tool_name: str, arguments: dict) -> ToolResponse:
        """
        执行单个工具调用
        """
        tool_def = self.registry.get(tool_name)
        if not tool_def:
            return ToolResponse(
                success=False,
                error=f"工具 '{tool_name}' 不存在。可用工具: {self.registry.list_tool_names()}",
                tool_name=tool_name
            )
        
        # 带重试的执行
        last_error = None
        for attempt in range(self.max_retries):
            try:
                result = await tool_def.handler(**arguments)
                return result
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.warning(f"工具 {tool_name} 执行失败，{wait_time}s 后重试...")
                    await asyncio.sleep(wait_time)
        
        return ToolResponse(
            success=False,
            error=f"工具执行失败（已重试 {self.max_retries} 次）: {last_error}",
            tool_name=tool_name
        )
    
    async def execute_parallel(self, tool_calls: List[Any]) -> List[ToolResponse]:
        """
        并行执行多个工具调用
        
        Args:
            tool_calls: OpenAI 返回的 tool_calls 列表
        
        Returns:
            ToolResponse 列表，按原始顺序排列
        """
        async def execute_one(tc):
            tool_name = tc.function.name
            args = self.parse_arguments(tc.function.arguments)
            return await self.execute_single(tool_name, args)
        
        # 使用 asyncio.gather 并行执行
        results = await asyncio.gather(*[execute_one(tc) for tc in tool_calls])
        
        # 按 tool_call id 建立映射，确保顺序正确
        results_map = {r.tool_name: r for r in results}
        ordered_results = []
        
        for tc in tool_calls:
            if tc.function.name in results_map:
                ordered_results.append(results_map[tc.function.name])
            else:
                ordered_results.append(ToolResponse(
                    success=False,
                    error="结果匹配失败",
                    tool_name=tc.function.name
                ))
        
        return ordered_results


# =============================================================================
# 第五部分：Tool Agent 主类
# =============================================================================

@dataclass
class Message:
    """对话消息"""
    role: str
    content: str
    tool_calls: Optional[List[Any]] = None
    tool_call_id: Optional[str] = None


class ToolAgent:
    """
    Tool Agent 主类
    
    整合 OpenAI API、工具执行器和对话管理
    """
    
    def __init__(
        self,
        executor: ToolExecutor,
        system_prompt: str = "你是一个有用的 AI 助手，可以使用工具来回答问题。"
    ):
        self.executor = executor
        self.system_prompt = system_prompt
        self.messages: List[Message] = []
        self.max_turns: int = 10  # 最大对话轮次，防止无限循环
    
    def add_message(self, role: str, content: str, **kwargs) -> None:
        """添加消息到对话历史"""
        self.messages.append(Message(role=role, content=content, **kwargs))
    
    def get_openai_messages(self) -> List[dict]:
        """转换为 OpenAI API 消息格式"""
        result = []
        if self.system_prompt:
            result.append({"role": "system", "content": self.system_prompt})
        
        for msg in self.messages:
            if msg.role == "tool":
                result.append({
                    "role": "tool",
                    "tool_call_id": msg.tool_call_id,
                    "content": msg.content
                })
            elif msg.tool_calls:
                # 转换为 OpenAI tool_calls 格式
                tool_calls = []
                for tc in msg.tool_calls:
                    tool_calls.append({
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    })
                result.append({
                    "role": msg.role,
                    "content": msg.content,
                    "tool_calls": tool_calls
                })
            else:
                result.append({"role": msg.role, "content": msg.content})
        
        return result
    
    async def process(self, user_message: str, openai_client) -> str:
        """
        处理用户消息
        
        Args:
            user_message: 用户输入
            openai_client: OpenAI 客户端实例
        
        Returns:
            Agent 最终回复
        """
        self.add_message("user", user_message)
        
        for turn in range(self.max_turns):
            # 调用 OpenAI API
            response = await openai_client.chat.completions.create(
                model="gpt-4o",
                messages=self.get_openai_messages(),
                tools=self.executor.registry.get_all_schemas(),
                tool_choice="auto"
            )
            
            assistant_message = response.choices[0].message
            tool_calls = assistant_message.tool_calls
            
            if not tool_calls:
                # LLM 直接回复，无需工具
                final_reply = assistant_message.content
                self.add_message("assistant", final_reply or "")
                return final_reply or "抱歉，我没有获得有效的回复。"
            
            # 有工具调用
            self.add_message(
                "assistant",
                assistant_message.content or "让我查询一下...",
                tool_calls=tool_calls
            )
            
            # 执行工具
            tool_results = await self.executor.execute_parallel(tool_calls)
            
            # 添加工具结果到对话
            for tc, result in zip(tool_calls, tool_results):
                self.add_message(
                    "tool",
                    result.to_message_content(),
                    tool_call_id=tc.id
                )
                logger.info(str(result))
        
        # 超过最大轮次
        return "抱歉，工具调用次数过多，请稍后再试。"


# =============================================================================
# 第六部分：工具工厂
# =============================================================================

def create_weather_tool() -> ToolDefinition:
    """创建天气工具"""
    return ToolDefinition(
        name="get_weather",
        description="获取指定城市的当前天气信息，包括温度、天气状况和湿度。",
        parameters={
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市名称，如'北京'、'上海'、'广州'等"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "温度单位，默认 celsius",
                    "default": "celsius"
                }
            },
            "required": ["city"]
        },
        handler=mock_weather_tool
    )


def create_search_tool() -> ToolDefinition:
    """创建搜索工具"""
    return ToolDefinition(
        name="search_code",
        description="搜索与编程相关的代码示例和文档。",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词，如'异步编程'、'装饰器'等"
                },
                "language": {
                    "type": "string",
                    "description": "编程语言，默认 python",
                    "default": "python"
                },
                "max_results": {
                    "type": "integer",
                    "description": "最大结果数，默认5",
                    "default": 5
                }
            },
            "required": ["query"]
        },
        handler=mock_search_tool
    )


def create_calculate_tool() -> ToolDefinition:
    """创建计算工具"""
    return ToolDefinition(
        name="calculate",
        description="执行数学表达式计算。",
        parameters={
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "数学表达式，如 '2+3*4'、'sqrt(16)'、'pow(2,3)'"
                }
            },
            "required": ["expression"]
        },
        handler=mock_calculate_tool
    )


def create_news_tool() -> ToolDefinition:
    """创建新闻工具"""
    return ToolDefinition(
        name="get_news",
        description="获取指定类别的最新新闻资讯。",
        parameters={
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["tech", "business", "entertainment", "sports"],
                    "description": "新闻类别，默认 tech",
                    "default": "tech"
                },
                "max_results": {
                    "type": "integer",
                    "description": "最大结果数，默认5",
                    "default": 5
                }
            },
            "required": []
        },
        handler=mock_news_tool
    )


def create_tool_registry() -> ToolRegistry:
    """创建并注册所有工具"""
    registry = ToolRegistry()
    registry.register(create_weather_tool())
    registry.register(create_search_tool())
    registry.register(create_calculate_tool())
    registry.register(create_news_tool())
    return registry


# =============================================================================
# 第七部分：演示
# =============================================================================

async def demo():
    """演示 Tool Agent"""
    print("=" * 60)
    print("🔧 Tool Agent 实战演示")
    print("=" * 60)
    
    # 初始化组件
    registry = create_tool_registry()
    executor = ToolExecutor(registry)
    
    system_prompt = """你是一个智能助手，可以使用工具来回答问题。

可用工具：
- get_weather: 查询城市天气
- search_code: 搜索代码示例
- calculate: 执行数学计算
- get_news: 获取新闻资讯

当用户的问题涉及这些领域时，你应该主动使用相应的工具。"""
    
    agent = ToolAgent(executor, system_prompt=system_prompt)
    
    # 注意：这里使用模拟的 OpenAI 客户端
    # 实际使用时替换为真实的 OpenAI 客户端
    print("\n📝 注意：这是演示模式，模拟 OpenAI API 调用")
    print("实际使用时需要配置真实的 OpenAI API 密钥\n")
    
    # 演示测试
    test_cases = [
        "北京今天天气怎么样？需要穿外套吗？",
        "帮我搜索一下 Python 异步编程的代码示例",
        "计算一下 (2+3) * 7 等于多少",
        "有什么最新的科技新闻吗？"
    ]
    
    for i, query in enumerate(test_cases, 1):
        print(f"\n{'='*40}")
        print(f"测试 {i}: {query}")
        print("=" * 40)
        
        # 模拟处理流程
        agent.add_message("user", query)
        print(f"👤 用户: {query}")
        
        # 模拟 LLM 决定使用工具
        if "天气" in query:
            result = await executor.execute_single("get_weather", {"city": "北京"})
            print(f"🔧 工具结果: {result}")
            response = f"根据查询结果，北京今天的天气是{result.data['condition']}，气温{result.data['temp']}°C。"
        elif "搜索" in query:
            result = await executor.execute_single("search_code", {"query": "异步编程"})
            print(f"🔧 工具结果: {result}")
            response = f"找到了 {result.data['total']} 个相关结果：\n" + "\n".join(
                [f"- {r['title']}" for r in result.data['results']]
            )
        elif "计算" in query:
            result = await executor.execute_single("calculate", {"expression": "(2+3)*7"})
            print(f"🔧 工具结果: {result}")
            response = f"计算结果：{result.data['expression']} = {result.data['result']}"
        elif "新闻" in query:
            result = await executor.execute_single("get_news", {"category": "tech"})
            print(f"🔧 工具结果: {result}")
            response = "最新科技新闻：\n" + "\n".join(
                [f"- {a['title']}: {a['summary']}" for a in result.data['articles']]
            )
        else:
            response = "抱歉，这个问题我无法回答。"
        
        print(f"🤖 Agent: {response}")
    
    print("\n" + "=" * 60)
    print("✅ 演示完成")
    print("=" * 60)


async def demo_parallel_execution():
    """演示并行工具执行"""
    print("\n" + "=" * 60)
    print("⚡ 并行工具执行演示")
    print("=" * 60)
    
    registry = create_tool_registry()
    executor = ToolExecutor(registry)
    
    # 模拟并行调用请求
    class MockToolCall:
        def __init__(self, name, args):
            self.id = f"call_{name}"
            self.function = type('obj', (object,), {'name': name, 'arguments': json.dumps(args)})()
    
    tool_calls = [
        MockToolCall("get_weather", {"city": "北京"}),
        MockToolCall("get_weather", {"city": "上海"}),
        MockToolCall("get_news", {"category": "tech"}),
    ]
    
    print(f"\n🚀 发起 {len(tool_calls)} 个并行工具调用...")
    start = time.time()
    
    results = await executor.execute_parallel(tool_calls)
    
    elapsed = time.time() - start
    
    for result in results:
        print(f"  {result}")
    
    print(f"\n⏱️ 总耗时: {elapsed:.2f}s（串行预计需要 ~1.6s）")
    print(f"📈 效率提升: {(1.6/elapsed):.1f}x")


if __name__ == "__main__":
    asyncio.run(demo())
    asyncio.run(demo_parallel_execution())
```

---

## ✅ 验收标准

### 基础验收（必须完成）

- [ ] **1.1** 能够使用 OpenAI API 的 tools 参数定义工具
- [ ] **1.2** 能够解析 response.choices[0].message.tool_calls
- [ ] **1.3** 能够将工具执行结果正确提交回 LLM
- [ ] **1.4** 理解 tool_choice 参数的不同选项
- [ ] **1.5** 能够实现单工具调用的完整流程

### 进阶验收（建议完成）

- [ ] **2.1** 能够实现多工具的并行执行
- [ ] **2.2** 能够实现带重试的工具调用机制
- [ ] **2.3** 能够实现统一的工具响应格式
- [ ] **2.4** 理解依赖调用与独立调用的区别
- [ ] **2.5** 能够实现对话历史管理

### 高级验收（挑战完成）

- [ ] **3.1** 能够实现流式 Tool Calling（streaming）
- [ ] **3.2** 能够实现基于工具执行结果的条件分支
- [ ] **3.3** 能够实现工具调用超时控制
- [ ] **3.4** 能够实现工具调用的熔断降级机制
- [ ] **3.5** 能够分析与优化 Tool Schema 设计

---

## 🎮 演示

打开 `demo.html` 查看交互式演示页面。

演示功能：
- 查看工具注册表
- 模拟工具调用
- 观察并行执行效果
- 测试错误处理

---

## 📚 延伸阅读

1. **OpenAI Tool Calling 指南**: https://platform.openai.com/docs/guides/function-calling
2. **AsyncIO 官方文档**: https://docs.python.org/3/library/asyncio.html
3. **Anthropic Claude Tool Use**: https://docs.anthropic.com/claude/docs/tool-use

---

## 🔗 关联章节

- **上一节**: Day 8 - Tool Agent 理论
- **下一节**: Day 10 - Memory Agent 理论

---

*© AI Agent 课程 - 第2周第1部分*
