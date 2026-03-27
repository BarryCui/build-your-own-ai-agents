"""
Day 1: Python面向对象 - Agent的骨架
=====================================

今天我们构建Agent的基类，后续20天都在这个骨架上扩展。

运行:
    python code.py

学到什么:
- 如何用class定义Agent
- __init__ 构造函数
- self 是什么
- 属性 vs 方法
- 继承的基本概念
"""

import time
from datetime import datetime
from typing import List, Optional, Dict, Any


# ============================================
# 第一步：最简单的Agent类
# ============================================

class Agent:
    """最简单的Agent——只有名字和自我介绍"""

    def __init__(self, name: str):
        """
        构造函数：创建Agent实例时调用
        self 是当前实例的引用
        """
        self.name = name

    def greet(self) -> str:
        """打招呼方法"""
        return f"你好！我是 {self.name}，一个AI Agent 🤖"


# 测试
if __name__ == "__main__":
    bot = Agent("小明")
    print(bot.greet())


# ============================================
# 第二步：加入状态（属性）
# ============================================

class StatefulAgent:
    """有状态的Agent——能记住自己被问过多少次"""

    def __init__(self, name: str):
        self.name = name
        self.question_count = 0       # 计数器属性
        self.created_at = datetime.now()
        self.is_alive = True

    def answer(self, question: str) -> str:
        """回答问题，同时记录次数"""
        self.question_count += 1
        return f"[问题#{self.question_count}] 你问: {question} → 回答中..."

    def get_stats(self) -> Dict[str, Any]:
        """返回Agent的统计信息"""
        return {
            "name": self.name,
            "questions_answered": self.question_count,
            "uptime_seconds": (datetime.now() - self.created_at).seconds,
            "status": "active" if self.is_alive else "inactive"
        }


# ============================================
# 第三步：方法链式调用（返回self）
# ============================================

class ChainableAgent:
    """支持链式调用的Agent"""

    def __init__(self, name: str):
        self.name = name
        self.memory: List[str] = []
        self.tools: List[str] = []

    def learn(self, fact: str) -> 'ChainableAgent':
        """学习新知识（链式调用）"""
        self.memory.append(fact)
        return self  # 返回self才能链式调用

    def add_tool(self, tool: str) -> 'ChainableAgent':
        """添加工具（链式调用）"""
        self.tools.append(tool)
        return self

    def introduce(self) -> str:
        """自我介绍"""
        return (
            f"我是 {self.name}。\n"
            f"我知道 {len(self.memory)} 件事。\n"
            f"我会 {', '.join(self.tools) if self.tools else '基本对话'}。"
        )


# 链式调用演示
if __name__ == "__main__":
    agent = ChainableAgent("小智")
    agent.learn("Python是一种编程语言").learn("AI Agent是一种智能程序").add_tool("搜索")
    agent.add_tool("计算").add_tool("代码执行")
    print(agent.introduce())


# ============================================
# 第四步：继承——构建专用Agent
# ============================================

class BaseAgent:
    """
    基础Agent类——所有Agent的父类

    OOP继承的好处：
    1. 代码复用：公共逻辑放在父类
    2. 多态：不同子类有不同行为
    3. 易于扩展：新增Agent只需继承
    """

    def __init__(self, name: str, personality: str = "helpful"):
        self.name = name
        self.personality = personality
        self.memory: List[Dict[str, str]] = []
        self.tools: List[str] = []
        self.created_at = datetime.now()

    def think(self, message: str) -> str:
        """思考方法——被子类重写"""
        return f"[{self.name}思考中] {message}"

    def remember(self, event: str, role: str = "user") -> None:
        """记录对话到记忆"""
        self.memory.append({
            "role": role,
            "content": event,
            "timestamp": datetime.now().isoformat()
        })

    def get_memory_count(self) -> int:
        return len(self.memory)


class QA_Agent(BaseAgent):
    """问答Agent——继承自BaseAgent"""

    def __init__(self, name: str = "QA助手"):
        super().__init__(name, personality="helpful")
        self.questions_answered = 0

    def answer(self, question: str) -> str:
        """回答问题"""
        self.questions_answered += 1
        self.remember(f"Q: {question}", "user")

        # Demo回复
        answer = f"【{self.name}】关于「{question}」的回答..."
        self.remember(f"A: {answer}", "assistant")
        return answer

    def get_stats(self) -> Dict[str, Any]:
        stats = {
            "name": self.name,
            "questions_answered": self.questions_answered,
            "memory_items": self.get_memory_count()
        }
        return stats


# ============================================
# 第五步：完整的Agent骨架（今天的最终版本）
# ============================================

class Agent:
    """
    完整的Agent骨架——21天课程的基准类

    属性:
        name: Agent的名字
        personality: Agent的性格设定
        memory: 对话历史
        tools: Agent可用的工具列表
        facts: 结构化事实存储

    方法:
        think(): 思考
        act(): 执行动作
        observe(): 观察结果
        learn(): 学习新知识
        run_cycle(): 完整的思考-行动-观察循环
    """

    def __init__(
        self,
        name: str,
        personality: str = "helpful",
        model: str = "gpt-3.5-turbo"
    ):
        # 基本属性
        self.name = name
        self.personality = personality
        self.model = model
        self.is_running = False

        # 记忆系统
        self.memory: List[Dict[str, str]] = []
        self.facts: Dict[str, str] = {}

        # 工具系统
        self.tools: List[Dict[str, Any]] = []

        # 统计
        self.created_at = datetime.now()
        self.turn_count = 0

        print(f"✅ Agent '{self.name}' 初始化完成")
        print(f"   性格: {self.personality}")
        print(f"   模型: {self.model}")

    # ---- 核心方法 ----

    def think(self, message: str) -> str:
        """思考：处理输入，决定如何响应"""
        self.turn_count += 1
        return f"[Think #{self.turn_count}] 处理: {message[:50]}..."

    def act(self, thought: str) -> str:
        """行动：根据思考结果执行"""
        return f"[Act] 执行: {thought}"

    def observe(self, action_result: str) -> str:
        """观察：分析行动结果"""
        return f"[Observe] 结果: {action_result[:50]}..."

    def run_cycle(self, user_input: str) -> str:
        """运行一个完整的思考-行动-观察循环"""
        thought = self.think(user_input)
        action = self.act(thought)
        observation = self.observe(action)
        self.remember(user_input, "user")
        self.remember(observation, "agent")
        return observation

    # ---- 记忆系统 ----

    def remember(self, content: str, role: str = "user") -> None:
        """将内容加入记忆"""
        self.memory.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def recall(self, query: str) -> List[str]:
        """搜索记忆（简单实现）"""
        results = [
            m["content"] for m in self.memory
            if query.lower() in m["content"].lower()
        ]
        return results

    def learn_fact(self, key: str, value: str) -> None:
        """学习一个事实"""
        self.facts[key] = value
        print(f"📝 学习: {key} = {value}")

    # ---- 工具系统 ----

    def register_tool(self, name: str, description: str, func: callable) -> None:
        """注册一个工具"""
        self.tools.append({
            "name": name,
            "description": description,
            "function": func
        })
        print(f"🔧 注册工具: {name}")

    def list_tools(self) -> List[str]:
        """列出所有可用工具"""
        return [t["name"] for t in self.tools]

    # ---- 工具：内置计算器 ----

    def add(self, a: float, b: float) -> float:
        """加法工具"""
        result = a + b
        self.remember(f"计算: {a} + {b} = {result}", "tool")
        return result

    def subtract(self, a: float, b: float) -> float:
        """减法工具"""
        return a - b

    def calculate(self, expression: str) -> Optional[float]:
        """计算器工具"""
        try:
            if '+' in expression:
                parts = expression.split('+')
                return self.add(float(parts[0]), float(parts[1]))
            elif '-' in expression:
                parts = expression.split('-')
                return self.subtract(float(parts[0]), float(parts[1]))
        except:
            return None
        return None

    # ---- 演示入口 ----

    def demo(self) -> None:
        """运行演示"""
        print("\n" + "=" * 50)
        print(f"🎮 {self.name} Agent 演示")
        print("=" * 50)

        # 基本对话
        print("\n--- 基本对话 ---")
        response = self.run_cycle("今天天气怎么样？")
        print(f"User: 今天天气怎么样？")
        print(f"Agent: {response}")

        # 使用工具
        print("\n--- 使用工具 ---")
        self.register_tool("calculator", "执行数学计算", self.calculate)
        result = self.calculate("100 + 200")
        print(f"计算 100 + 200 = {result}")

        # 学习事实
        print("\n--- 学习 ---")
        self.learn_fact("主人", "小明")
        self.learn_fact("年龄", "25岁")

        # 记忆搜索
        print("\n--- 记忆搜索 ---")
        self.remember("用户问了一个关于天气的问题", "user")
        results = self.recall("天气")
        print(f"搜索'天气': 找到 {len(results)} 条记忆")

        print("\n" + "=" * 50)
        print("✅ 演示完成！这是你的第一个Agent骨架")
        print("=" * 50)


# ============================================
# 🚀 入口：运行Agent演示
# ============================================

if __name__ == "__main__":
    # 创建Agent
    my_agent = Agent(
        name="小智",
        personality="聪明、友好、有耐心",
        model="gpt-3.5-turbo"
    )

    # 运行演示
    my_agent.demo()
