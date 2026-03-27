# Day 8: Tool Agent 理论

**难度:** ⭐⭐⭐  
**状态:** ✅ 完成  
**时间:** ~2小时  
**周:** 第2周 · 第1部分

---

## 🎯 今日目标

通过本节学习，你将掌握：
1. 理解什么是 Tool Agent 及其在 AI Agent 中的核心地位
2. 掌握 Tool/Function Calling 的标准化定义方式
3. 理解 Tool Agent 的架构设计与核心组件
4. 学会设计可靠的 Tool Schema，避免常见陷阱
5. 理解 Tool 选择策略与执行流程

---

## 📚 理论

### 理论一：Tool Agent 的本质

> **💡 KEY INSIGHT**
> Tool Agent 是将 LLM 从"纯语言模型"升级为"执行引擎"的关键组件。它让 AI 不再只是生成文本，而是能够真正操作世界。

#### 什么是 Tool（工具）？

**工具（Tool）** 是 Agent 与外部世界交互的接口。它是一种结构化的函数定义，Agent 可以根据用户请求动态调用这些函数来完成特定任务。

```
传统 LLM：输入 → 生成文本 → 输出
Tool Agent：输入 → 理解意图 → 选择工具 → 执行 → 观察结果 → 响应
```

#### 工具的三要素

一个完整的工具由以下三要素组成：

| 要素 | 作用 | 示例 |
|------|------|------|
| **名称 (name)** | 唯一标识工具 | `get_weather`, `search_code` |
| **描述 (description)** | 让 LLM 理解何时使用 | "获取指定城市的天气信息" |
| **参数 (parameters)** | 工具需要的输入 | `{"city": "北京", "unit": "celsius"}` |

#### 工具调用流程

```
User: "北京今天天气怎么样？"
          │
          ▼
┌─────────────────────────────────┐
│         LLM Reasoning           │
│  "用户想知道天气，我需要调用     │
│   get_weather 工具"              │
└─────────────────────────────────┘
          │
          ▼
   Tool Call Request
   {
     "name": "get_weather",
     "arguments": {"city": "北京"}
   }
          │
          ▼
┌─────────────────────────────────┐
│      Tool Executor              │
│   执行 get_weather(city="北京") │
└─────────────────────────────────┘
          │
          ▼
   Tool Response
   {"temperature": 22, "condition": "晴"}
          │
          ▼
┌─────────────────────────────────┐
│         LLM Reasoning           │
│  "工具返回了天气数据，我来生成   │
│   自然语言回复"                  │
└─────────────────────────────────┘
          │
          ▼
Agent: "北京今天天气晴朗，气温22°C..."
```

---

### 理论二：OpenAI Tool Schema 规范

> **💡 KEY INSIGHT**
> Tool Schema 的设计直接影响 LLM 能否准确选择和调用工具。一个模糊的描述可能导致 LLM 选错工具或误解参数含义。

#### JSON Schema for Tools

OpenAI 采用 JSON Schema 来定义工具参数，这是行业标准格式：

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "获取指定城市的当前天气信息",
    "parameters": {
      "type": "object",
      "properties": {
        "city": {
          "type": "string",
          "description": "城市名称，使用中文，如：北京、上海、东京"
        },
        "unit": {
          "type": "string",
          "enum": ["celsius", "fahrenheit"],
          "description": "温度单位，默认 celsius（摄氏度）"
        }
      },
      "required": ["city"]
    }
  }
}
```

#### 参数类型详解

| JSON Schema 类型 | Python 类型 | 说明 |
|-------------------|-------------|------|
| `string` | `str` | 字符串 |
| `integer` | `int` | 整数 |
| `number` | `float` | 浮点数 |
| `boolean` | `bool` | 布尔值 |
| `array` | `list` | 数组 |
| `object` | `dict` | 对象 |
| `enum` | `Literal["a", "b"]` | 枚举值 |

#### required 字段的艺术

`required` 数组定义哪些参数是必须提供的。但请注意：

**❌ 错误做法：把所有参数都设为 required**
```json
"required": ["city", "unit", "lang", "timeout"]
```
这会导致 LLM 在不需要可选参数时也尝试提供它们，增加出错概率。

**✅ 正确做法：只把核心参数设为 required**
```json
"required": ["city"]
```
可选参数使用默认值，让 LLM 灵活处理。

---

### 理论三：Tool Agent 架构设计

> **💡 KEY INSIGHT**
> Tool Agent 的核心不是"有多少工具"，而是"如何让 LLM 准确理解和选择工具"。工具不在于多，而在于精。

#### 核心架构组件

```
┌─────────────────────────────────────────────────────────────┐
│                      Tool Agent 架构                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   User Input  │───▶│  Router/     │───▶│   LLM        │  │
│  │              │    │  Intent      │    │   Engine     │  │
│  └──────────────┘    │  Detection   │    └──────────────┘  │
│                      └──────────────┘           │           │
│                                                  │           │
│                                                  ▼           │
│                      ┌──────────────┐    ┌──────────────┐  │
│                      │   Result    │◀───│   Tool       │  │
│                      │   Synthesiz │    │   Selector   │  │
│                      └──────────────┘    └──────────────┘  │
│                                                  │           │
│                                        ┌────────┴────────┐  │
│                                        ▼                 ▼  │
│                               ┌────────────┐    ┌────────────┐│
│                               │  Tool A    │    │  Tool B    ││
│                               │  Executor  │    │  Executor  ││
│                               └────────────┘    └────────────┘│
└─────────────────────────────────────────────────────────────┘
```

#### Router（路由层）

**职责**：分析用户意图，决定是否需要调用工具

```python
class ToolRouter:
    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools
    
    def should_use_tool(self, user_message: str) -> bool:
        """
        判断用户消息是否需要调用工具
        """
        # 简单规则：检测是否涉及实时信息、计算等
        tool_trigger_keywords = [
            "天气", "搜索", "查询", "计算",
            "现在的", "今天", "明天", "实时"
        ]
        return any(kw in user_message for kw in tool_trigger_keywords)
```

#### Tool Selector（工具选择器）

**职责**：从可用工具列表中选择最合适的一个

```python
class ToolSelector:
    def select(self, user_message: str, available_tools: list) -> str:
        """
        选择最匹配的工具名称
        """
        # 基于关键词的简单选择
        # 实际应用中会使用 LLM 来做更智能的选择
        ...
```

#### Tool Executor（工具执行器）

**职责**：执行具体的工具调用并处理结果

```python
class ToolExecutor:
    def __init__(self, tool_registry: dict):
        self.registry = tool_registry  # name -> function
    
    def execute(self, tool_name: str, arguments: dict) -> Any:
        """
        执行工具调用
        """
        if tool_name not in self.registry:
            raise ValueError(f"Unknown tool: {tool_name}")
        
        tool_func = self.registry[tool_name]
        return tool_func(**arguments)
```

---

### 理论四：Tool Schema 设计最佳实践

> **💡 KEY INSIGHT**
> 好的 Tool Schema 是"自解释的"——即使不看代码，LLM 也能通过 description 准确理解何时使用、如何使用。

#### 描述的黄金法则

**1. 描述要具体，不要模糊**

❌ 差描述：
```json
"description": "搜索内容"
```

✅ 好描述：
```json
"description": "在互联网上搜索关键词，返回相关的网页标题、URL和摘要。适用于需要获取最新信息或不知道答案的问题。"
```

**2. 参数描述要说明格式和示例**

```json
"properties": {
    "query": {
        "type": "string",
        "description": "搜索关键词，建议使用简洁的关键词组合而非完整句子。例如：'Python 异步编程' 而非 '请帮我搜索一下Python异步编程的相关内容'"
    },
    "max_results": {
        "type": "integer",
        "description": "返回结果数量，范围1-10，默认5"
    }
}
```

**3. 使用 enum 限制取值**

❌ 不用 enum：
```json
"unit": {"type": "string"}  // LLM 可能输出 "摄氏度" 而非 "celsius"
```

✅ 使用 enum：
```json
"unit": {
    "type": "string",
    "enum": ["celsius", "fahrenheit"],
    "description": "温度单位：celsius（摄氏度）或 fahrenheit（华氏度）"
}
```

#### 避免 Tool Schema 反模式

**反模式 1：工具职责不单一**
```json
// ❌ 一个工具做太多事情
{
  "name": "search_and_summarize",
  "description": "搜索内容并进行总结..."
}
// 这会让 LLM 难以判断何时应该调用
```

**正确做法：单一职责**
```json
// ✅ 拆分为两个独立工具
{"name": "search", "description": "搜索互联网内容..."}
{"name": "summarize", "description": "总结文本内容..."}
```

**反模式 2：参数嵌套过深**
```json
// ❌ 嵌套层级过多
{
  "properties": {
    "filter": {
      "properties": {
        "date_range": {
          "properties": {
            "start": {"type": "string"},
            "end": {"type": "string"}
          }
        }
      }
    }
  }
}
```

**正确做法：扁平化参数**
```json
// ✅ 扁平化设计
{
  "properties": {
    "start_date": {"type": "string"},
    "end_date": {"type": "string"}
  }
}
```

---

## 🐛 常见坑

### 🐛 坑1：Tool Schema 描述过于简洁导致 LLM 选错工具

**问题现象**：
LLM 经常选错工具，或者即使选对工具也传错参数。

**根本原因**：
Tool 的 description 写得太简略，LLM 无法准确判断何时该用、怎么传参。

**解决方案**：
1. 每个 tool 的 description 至少 2-3 句话
2. 说明工具的能力范围和限制
3. 给参数添加丰富的 description

```python
# ✅ 好的 Tool 定义
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "获取指定城市的当前天气信息。"
                "返回温度、湿度、风速、天气状况等数据。"
                "注意：此工具只能查询已支持的城市列表中的城市。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": (
                            "目标城市的中文名称，如'北京'、'上海'、'杭州'。"
                            "不接受英文名、别名或不在支持列表中的城市名。"
                        )
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "温度单位，默认 celsius"
                    }
                },
                "required": ["city"]
            }
        }
    }
]
```

---

### 🐛 坑2：required 参数过多导致调用失败

**问题现象**：
LLM 调用工具时经常报错，说缺少某个参数，但实际上这个参数有默认值即可。

**根本原因**：
把所有参数都放入 `required` 数组，包括那些应该有默认值的可选参数。

**解决方案**：
严格区分必填和可选参数。可选参数一定要设置 `default` 值。

```python
# ❌ 错误：所有参数都是 required
parameters = {
    "type": "object",
    "properties": {
        "city": {"type": "string"},
        "unit": {"type": "string", "default": "celsius"},
        "lang": {"type": "string", "default": "zh"}
    },
    "required": ["city", "unit", "lang"]  # 错误！
}

# ✅ 正确：只有必要的参数是 required
parameters = {
    "type": "object",
    "properties": {
        "city": {"type": "string"},
        "unit": {"type": "string", "default": "celsius"},
        "lang": {"type": "string", "default": "zh"}
    },
    "required": ["city"]  # 只有 city 是必须的
}
```

---

### 🐛 坑3：工具返回数据格式不一致导致 LLM 解析失败

**问题现象**：
LLM 调用工具后，收到返回结果但无法正确理解或解析。

**根本原因**：
工具返回的数据格式不统一——有时候返回字符串，有时候返回字典；有时候有某个字段，有时候没有。

**解决方案**：
1. 定义统一的返回格式 schema
2. 所有工具必须返回相同结构
3. 始终包含 `status`、`message`、`data` 字段

```python
def create_tool_response(success: bool, data: Any = None, error: str = None) -> dict:
    """
    统一工具返回格式
    """
    response = {
        "status": "success" if success else "error",
        "message": "",
        "data": data
    }
    if error:
        response["message"] = error
    return response

# 使用示例
def get_weather(city: str) -> dict:
    try:
        weather_data = weather_api.get(city)
        return create_tool_response(True, data=weather_data)
    except Exception as e:
        return create_tool_response(False, error=str(e))
```

---

### 🐛 坑4：缺少 Tool 调用超时处理导致 Agent 卡死

**问题现象**：
Agent 在调用某个工具后长时间无响应，甚至完全卡住。

**根本原因**：
工具调用没有设置超时时间，网络问题或服务挂起会导致 Agent 永久等待。

**解决方案**：
1. 所有工具执行都要有超时机制
2. 超时后返回明确的错误信息
3. Agent 端要能处理工具超时并给出友好回复

```python
import signal

class TimeoutException(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutException("Tool execution timed out")

def execute_with_timeout(func, args, timeout_seconds=30):
    """
    带超时的工具执行
    """
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout_seconds)
    try:
        result = func(**args)
        signal.alarm(0)  # 取消闹钟
        return result
    except TimeoutException:
        return {
            "status": "error",
            "message": f"工具执行超时（{timeout_seconds}秒），请稍后重试"
        }
```

---

### 🐛 坑5：LLM 产生幻觉工具调用（工具不存在）

**问题现象**：
LLM 返回的 tool_calls 中包含一个不存在的工具名，导致执行失败。

**根本原因**：
1. Tool 列表没有正确传递给 LLM
2. LLM 幻觉了一个看起来合理但实际不存在的工具

**解决方案**：
1. 确保 tool_calls 中的 name 必须在可用工具列表中
2. 添加验证逻辑，拒绝执行不存在的工具
3. 如果 LLM 调用了不存在的工具，返回提示让 LLM 重试

```python
def validate_tool_call(tool_call: dict, available_tools: list) -> dict:
    """
    验证工具调用的合法性
    """
    tool_name = tool_call.get("name")
    available_tool_names = [t["function"]["name"] for t in available_tools]
    
    if tool_name not in available_tool_names:
        return {
            "valid": False,
            "error": f"工具 '{tool_name}' 不存在。可用工具: {available_tool_names}"
        }
    
    return {"valid": True}

# 在执行前验证
validation = validate_tool_call(tool_call, tools)
if not validation["valid"]:
    return f"错误：{validation['error']}。请重新选择正确的工具。"
```

---

## 💻 代码

### 代码结构

```
day-08-tool-agent/
├── README.md           # 本文档
├── code.py             # 核心代码实现
└── demo.html           # 交互式演示页面
```

### code.py 完整实现

```python
"""
Day 8: Tool Agent 理论 - 代码实现

本文件演示了 Tool Agent 的核心组件实现：
1. Tool Schema 定义
2. Tool Executor 执行器
3. Tool Agent 主循环
4. 错误处理与重试机制
"""

import json
import time
import random
from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field
from enum import Enum


# =============================================================================
# 第一部分：Tool Schema 定义
# =============================================================================

class TemperatureUnit(Enum):
    """温度单位枚举"""
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"


@dataclass
class ToolParameter:
    """工具参数定义"""
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None
    enum: List[str] = field(default_factory=list)


@dataclass
class Tool:
    """工具定义"""
    name: str
    description: str
    parameters: List[ToolParameter]
    handler: Callable = None
    
    def to_openai_schema(self) -> dict:
        """转换为 OpenAI Tool Schema 格式"""
        properties = {}
        required = []
        
        for param in self.parameters:
            prop = {"type": param.type, "description": param.description}
            if param.enum:
                prop["enum"] = param.enum
            properties[param.name] = prop
            
            if param.required:
                required.append(param.name)
        
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }


# =============================================================================
# 第二部分：模拟工具实现
# =============================================================================

def get_weather_impl(city: str, unit: str = "celsius") -> dict:
    """
    模拟获取天气信息
    
    Args:
        city: 城市名称
        unit: 温度单位 (celsius/fahrenheit)
    
    Returns:
        天气信息字典
    """
    # 模拟天气数据
    weather_conditions = ["晴", "多云", "阴", "小雨", "雷阵雨", "雪"]
    temperatures = {
        "北京": 18, "上海": 22, "广州": 28, "深圳": 27,
        "杭州": 20, "成都": 19, "武汉": 21, "西安": 17
    }
    
    city_weather = temperatures.get(city, 20)
    condition = random.choice(weather_conditions)
    
    if unit == "fahrenheit":
        city_weather = int(city_weather * 9/5 + 32)
    
    return {
        "city": city,
        "temperature": city_weather,
        "unit": unit,
        "condition": condition,
        "humidity": random.randint(40, 90),
        "wind_speed": random.randint(5, 25)
    }


def search_code_impl(query: str, language: str = "python", max_results: int = 5) -> dict:
    """
    模拟代码搜索功能
    
    Args:
        query: 搜索关键词
        language: 编程语言
        max_results: 最大结果数
    
    Returns:
        搜索结果列表
    """
    # 模拟搜索结果
    results = [
        {
            "title": f"Python中使用{query}的示例",
            "url": f"https://example.com/python-{query}-example",
            "snippet": f"这是一个关于{query}的Python代码示例..."
        },
        {
            "title": f"{query}最佳实践",
            "url": f"https://example.com/{query}-best-practices",
            "snippet": f"本文档介绍了{query}的最佳实践方法..."
        }
    ]
    return {"query": query, "results": results[:max_results], "total": len(results)}


def calculate_impl(expression: str) -> dict:
    """
    模拟数学计算器
    
    Args:
        expression: 数学表达式，如 "2+3*4" 或 "sqrt(16)"
    
    Returns:
        计算结果
    """
    try:
        # 注意：实际应用中应该使用安全的计算器实现
        # 这里仅用于演示，实际不要用 eval
        result = eval(expression, {"sqrt": lambda x: x**0.5, "pow": pow})
        return {"expression": expression, "result": result, "success": True}
    except Exception as e:
        return {"expression": expression, "result": None, "success": False, "error": str(e)}


def get_news_impl(category: str = "tech", max_results: int = 5) -> dict:
    """
    模拟新闻获取功能
    
    Args:
        category: 新闻类别 (tech/business/entertainment/sports)
        max_results: 最大结果数
    
    Returns:
        新闻列表
    """
    news_db = {
        "tech": [
            {"title": "AI技术新突破", "summary": "最新AI模型在多项测试中超越人类..."},
            {"title": "量子计算新进展", "summary": "科学家成功实现100量子比特..."},
        ],
        "business": [
            {"title": "股市创新高", "summary": "今日股市大幅上涨，突破历史记录..."},
        ]
    }
    
    articles = news_db.get(category, news_db["tech"])
    return {"category": category, "articles": articles[:max_results]}


# =============================================================================
# 第三部分：Tool Executor 实现
# =============================================================================

class ToolExecutor:
    """
    工具执行器
    
    负责注册工具、执行调用、处理错误和超时
    """
    
    def __init__(self, timeout_seconds: int = 30):
        self.tools: Dict[str, Tool] = {}
        self.timeout_seconds = timeout_seconds
    
    def register_tool(self, tool: Tool) -> None:
        """注册一个工具"""
        self.tools[tool.name] = tool
        print(f"✅ 已注册工具: {tool.name}")
    
    def register_tools(self, tools: List[Tool]) -> None:
        """批量注册工具"""
        for tool in tools:
            self.register_tool(tool)
    
    def get_tool_schemas(self) -> List[dict]:
        """获取所有工具的 OpenAI Schema"""
        return [tool.to_openai_schema() for tool in self.tools.values()]
    
    def execute(self, tool_name: str, arguments: dict) -> dict:
        """
        执行工具调用
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
        
        Returns:
            执行结果
        """
        # 检查工具是否存在
        if tool_name not in self.tools:
            return {
                "status": "error",
                "error": f"工具 '{tool_name}' 不存在"
            }
        
        tool = self.tools[tool_name]
        
        # 参数验证
        validated_args = self._validate_arguments(tool, arguments)
        if isinstance(validated_args, dict) and "error" in validated_args:
            return validated_args
        
        # 执行工具
        try:
            start_time = time.time()
            
            if tool.handler:
                result = tool.handler(**validated_args)
            else:
                result = {"status": "error", "error": "工具未设置处理函数"}
            
            elapsed = time.time() - start_time
            
            return {
                "status": "success",
                "tool": tool_name,
                "result": result,
                "elapsed_ms": int(elapsed * 1000)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "tool": tool_name,
                "error": f"执行失败: {str(e)}"
            }
    
    def _validate_arguments(self, tool: Tool, arguments: dict) -> dict:
        """验证工具参数"""
        validated = {}
        
        for param in tool.parameters:
            value = arguments.get(param.name)
            
            # 检查必填参数
            if value is None:
                if param.required:
                    return {
                        "status": "error",
                        "error": f"缺少必填参数: {param.name}"
                    }
                elif param.default is not None:
                    validated[param.name] = param.default
                continue
            
            # 验证枚举值
            if param.enum and value not in param.enum:
                return {
                    "status": "error",
                    "error": f"参数 {param.name} 的值 '{value}' 不在允许的范围内: {param.enum}"
                }
            
            validated[param.name] = value
        
        return validated


# =============================================================================
# 第四部分：Tool Agent 实现
# =============================================================================

class ToolAgent:
    """
    Tool Agent 主类
    
    整合 LLM、工具执行器和对话管理
    """
    
    def __init__(self, executor: ToolExecutor):
        self.executor = executor
        self.conversation_history: List[dict] = []
    
    def add_message(self, role: str, content: str) -> None:
        """添加对话消息"""
        self.conversation_history.append({"role": role, "content": content})
    
    def process(self, user_message: str) -> str:
        """
        处理用户消息
        
        在实际应用中，这里会调用 LLM API。
        这里使用模拟的方式来演示流程。
        """
        self.add_message("user", user_message)
        
        # 模拟 LLM 决定是否调用工具
        tool_response = self._llm_decide_tool(user_message)
        
        if tool_response:
            # 调用工具
            tool_result = self.executor.execute(
                tool_response["name"],
                tool_response["arguments"]
            )
            
            # 将工具结果添加到对话
            tool_result_message = f"工具调用结果: {json.dumps(tool_result, ensure_ascii=False, indent=2)}"
            self.add_message("tool", tool_result_message)
            
            # 模拟 LLM 根据工具结果生成回复
            response = self._generate_response(user_message, tool_result)
        else:
            # 不需要工具，直接回复
            response = self._generate_direct_response(user_message)
        
        self.add_message("assistant", response)
        return response
    
    def _llm_decide_tool(self, message: str) -> Optional[dict]:
        """
        模拟 LLM 决定调用哪个工具
        
        实际应用中，这里会调用 LLM API 并传入 tools 参数，
        LLM 会返回 tool_calls。
        """
        message_lower = message.lower()
        
        # 简单的关键词匹配逻辑
        if "天气" in message:
            # 提取城市名
            city = "北京"
            for c in ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安"]:
                if c in message:
                    city = c
                    break
            
            return {"name": "get_weather", "arguments": {"city": city}}
        
        elif "搜索" in message or "代码" in message:
            return {"name": "search_code", "arguments": {"query": message}}
        
        elif "计算" in message or any(op in message for op in ["+", "-", "*", "/"]):
            # 提取表达式
            import re
            expr = re.search(r'[\d\+\-\*\/\(\)\s]+', message)
            if expr:
                return {"name": "calculate", "arguments": {"expression": expr.group().strip()}}
        
        elif "新闻" in message:
            return {"name": "get_news", "arguments": {"max_results": 3}}
        
        return None
    
    def _generate_response(self, user_message: str, tool_result: dict) -> str:
        """根据工具结果生成回复"""
        if tool_result["status"] == "error":
            return f"抱歉，调用工具时出错了：{tool_result.get('error')}"
        
        result = tool_result["result"]
        
        if tool_result["tool"] == "get_weather":
            return f"{result['city']}今天的天气是{result['condition']}，气温{result['temperature']}°{'F' if result['unit'] == 'fahrenheit' else 'C'}。"
        
        elif tool_result["tool"] == "search_code":
            return f"找到了{len(result['results'])}个相关结果：\n" + "\n".join(
                [f"- {r['title']}: {r['url']}" for r in result['results']]
            )
        
        elif tool_result["tool"] == "calculate":
            if result["success"]:
                return f"计算结果：{result['expression']} = {result['result']}"
            else:
                return f"计算失败：{result.get('error')}"
        
        elif tool_result["tool"] == "get_news":
            return f"最新{result['category']}新闻：\n" + "\n".join(
                [f"- {a['title']}: {a['summary']}" for a in result['articles']]
            )
        
        return "工具执行成功"
    
    def _generate_direct_response(self, message: str) -> str:
        """不需要工具时的直接回复"""
        responses = {
            "你好": "你好！有什么我可以帮你的吗？",
            "你是谁": "我是一个 Tool Agent，可以帮你查询天气、搜索代码、计算数学题等。",
            "谢谢": "不客气！还有什么需要帮助的吗？"
        }
        
        return responses.get(message, "我理解你的意思了。如果你需要查询天气、搜索代码或执行计算，请告诉我具体需求。")


# =============================================================================
# 第五部分：演示与测试
# =============================================================================

def demo():
    """演示 Tool Agent 的完整流程"""
    print("=" * 60)
    print("🔧 Tool Agent 演示")
    print("=" * 60)
    
    # 创建执行器
    executor = ToolExecutor()
    
    # 创建工具
    weather_tool = Tool(
        name="get_weather",
        description="获取指定城市的当前天气信息，包括温度、湿度、风速和天气状况。",
        parameters=[
            ToolParameter("city", "string", "目标城市名称，如'北京'、'上海'等"),
            ToolParameter("unit", "string", "温度单位", required=False, default="celsius", 
                         enum=["celsius", "fahrenheit"])
        ],
        handler=get_weather_impl
    )
    
    search_tool = Tool(
        name="search_code",
        description="在代码库或互联网上搜索与关键词相关的代码示例和文档。",
        parameters=[
            ToolParameter("query", "string", "搜索关键词，建议使用简洁的技术术语"),
            ToolParameter("language", "string", "编程语言", required=False, default="python"),
            ToolParameter("max_results", "integer", "最大返回结果数", required=False, default=5)
        ],
        handler=search_code_impl
    )
    
    calc_tool = Tool(
        name="calculate",
        description="执行数学表达式计算，支持加减乘除和常见数学函数。",
        parameters=[
            ToolParameter("expression", "string", "数学表达式，如 '2+3*4' 或 'sqrt(16)'")
        ],
        handler=calculate_impl
    )
    
    news_tool = Tool(
        name="get_news",
        description="获取指定类别的最新新闻资讯。",
        parameters=[
            ToolParameter("category", "string", "新闻类别", required=False, default="tech",
                         enum=["tech", "business", "entertainment", "sports"]),
            ToolParameter("max_results", "integer", "最大返回结果数", required=False, default=5)
        ],
        handler=get_news_impl
    )
    
    # 注册工具
    executor.register_tools([weather_tool, search_tool, calc_tool, news_tool])
    
    # 创建 Agent
    agent = ToolAgent(executor)
    
    # 演示对话
    test_messages = [
        "北京今天天气怎么样？",
        "帮我搜索一下 Python 异步编程的代码",
        "计算一下 (2+3)*4 等于多少",
        "给我看看最新的科技新闻"
    ]
    
    print("\n" + "=" * 60)
    print("💬 对话演示")
    print("=" * 60)
    
    for msg in test_messages:
        print(f"\n👤 用户: {msg}")
        response = agent.process(msg)
        print(f"🤖 Agent: {response}")
        print("-" * 40)


def demo_tool_schemas():
    """演示工具 Schema 的 OpenAI 格式"""
    executor = ToolExecutor()
    
    weather_tool = Tool(
        name="get_weather",
        description="获取指定城市的当前天气信息",
        parameters=[
            ToolParameter("city", "string", "城市名称"),
            ToolParameter("unit", "string", "温度单位", required=False, default="celsius",
                         enum=["celsius", "fahrenheit"])
        ]
    )
    
    executor.register_tool(weather_tool)
    
    print("=" * 60)
    print("📋 OpenAI Tool Schema 示例")
    print("=" * 60)
    print(json.dumps(executor.get_tool_schemas(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    demo()
    print("\n")
    demo_tool_schemas()
```

---

## ✅ 验收标准

### 基础验收（必须完成）

- [ ] **1.1** 理解 Tool Agent 的定义和核心作用
- [ ] **1.2** 掌握 OpenAI Tool Schema 的 JSON 结构
- [ ] **1.3** 能够定义一个包含 name、description、parameters 的 Tool
- [ ] **1.4** 理解 required 和 optional 参数的区别
- [ ] **1.5** 理解 Tool Executor 的职责和工作流程

### 进阶验收（建议完成）

- [ ] **2.1** 能够设计包含 enum 限制的参数
- [ ] **2.2** 能够实现带超时机制的 Tool Executor
- [ ] **2.3** 理解单一职责原则在工具设计中的应用
- [ ] **2.4** 能够实现工具返回结果的统一格式化
- [ ] **2.5** 理解 Router 和 Tool Selector 的区别

### 高级验收（挑战完成）

- [ ] **3.1** 能够设计多工具协同工作的 Agent 系统
- [ ] **3.2** 理解 Tool Schema 描述对 LLM 理解能力的影响
- [ ] **3.3** 能够处理工具调用失败并实现重试逻辑
- [ ] **3.4** 理解 Tool Agent 与传统 API 调用的本质区别
- [ ] **3.5** 能够分析并优化现有 Tool Schema 的设计

---

## 🎮 演示

打开 `demo.html` 查看交互式演示页面。

演示功能：
- 查看工具列表和 Schema
- 模拟工具调用
- 观察参数验证过程
- 测试错误处理

---

## 📚 延伸阅读

1. **OpenAI Function Calling 文档**: https://platform.openai.com/docs/guides/function-calling
2. **JSON Schema 规范**: https://json-schema.org/
3. **Anthropic Tool Use**: https://docs.anthropic.com/claude/docs/tool-use

---

## 🔗 关联章节

- **上一节**: Day 7 - Agent 部署深度探索
- **下一节**: Day 9 - Tool Agent 实战

---

*© AI Agent 课程 - 第2周第1部分*
