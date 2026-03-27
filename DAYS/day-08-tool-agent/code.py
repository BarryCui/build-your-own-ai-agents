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
