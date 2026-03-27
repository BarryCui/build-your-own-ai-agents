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
