# Day 1: Python面向对象 — Agent的数据结构基础

**难度:** ⭐ 入门  
**状态:** ✅ 就绪  
**时间:** ~2小时  
**周:** 第一周：基础铺垫

---

## 🎯 今日目标

理解Python面向对象编程（OOP）的核心概念，并学会用class设计AI Agent的数据结构。

## 🧠 为什么Agent需要面向对象？

AI Agent不是"会说话的API"。它是一个**有状态、能行动、会思考**的系统。

面向对象（OOP）完美契合Agent的核心特征：

| OOP概念 | Agent应用 |
|---------|----------|
| 类（Class） | Agent的蓝图/模板 |
| 实例（Instance） | 具体的Agent对象 |
| 属性（Attribute） | Agent的状态（memory、tools、profile） |
| 方法（Method） | Agent的行为（think、act、observe） |
| 继承（Inheritance） | 特定Agent继承通用Agent能力 |
| 封装（Encapsulation） | 内部实现对外部隐藏 |

## 📚 理论：Python OOP核心

### 1. 类与对象

```python
# 类是蓝图
class Dog:
    # __init__ 是构造函数，创建实例时自动调用
    def __init__(self, name: str, breed: str):
        self.name = name      # 实例属性
        self.breed = breed

# 对象是类的实例
my_dog = Dog("旺财", "金毛")
print(my_dog.name)  # 旺财
```

### 2. self是什么？

`self`是对**当前实例**的引用。类的方法第一个参数永远是self。

```python
class Agent:
    def __init__(self, name: str):
        self.name = name

    def greet(self):
        # self.name 访问当前实例的name属性
        return f"你好，我是{self.name}！"
```

### 3. 继承

子类继承父类的属性和方法：

```python
class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self.history = []

    def think(self, message: str):
        return f"[思考中] {message}"

class QA_Agent(BaseAgent):
    # 继承BaseAgent的所有属性和方法
    def answer(self, question: str):
        thought = self.think(question)
        return f"{thought} → 这是答案"
```

### 4. 封装（私有属性）

用下划线约定私有属性：

```python
class Agent:
    def __init__(self):
        self._internal_state = "normal"  # 受保护
        self.__api_key = "secret"         # 私有（名字重整）
```

---

## 💻 代码：构建你的第一个Agent

我们今天要构建一个基础的`BaseAgent`类，作为后续所有Agent的基类。

```python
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
        return {
            **super().get_memory_count().__self__,
            "questions_answered": self.questions_answered
        }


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
        profile: Agent的用户画像

    方法:
        think(): 思考
        act(): 执行动作
        observe(): 观察结果
        learn(): 学习新知识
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
            # 简单实现：只支持 + 和 -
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


# ============================================
# 🐛 常见坑与解决方案
# ============================================

"""
┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑1：TypeError: 'X' object is not subscriptable               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码：                                                        │
│    agent = Agent("小明")                                          │
│    print(agent["name"])  # ❌ TypeError                         │
│                                                                  │
│  原因：Python中用 [] 访问数据的方式叫"下标访问"（subscript），       │
│  只有 dict、list 等支持 __getitem__ 的类型才能用。                 │
│  class 实例默认不支持下标访问。                                     │
│                                                                  │
│  正确写法：                                                        │
│    print(agent.name)  # ✅ 用 . 属性访问                          │
│                                                                  │
│  或者你需要用下标访问，就用dict而不是class：                          │
│    agent = {"name": "小明", "age": 25}                            │
│    print(agent["name"])  # ✅                                    │
│                                                                  │
│  混淆点：初学者经常把 dict 的 ["key"] 访问和 class 的 .属性访问混用。 │
│  记住：class 用点(.)，dict 用方括号([])。                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑2：AttributeError — 忘记写 self                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码：                                                        │
│    class Agent:                                                  │
│        def __init__(self, name):                                │
│            self.name = name                                      │
│                                                                  │
│        def greet(self):                                          │
│            return f"你好，我是{name}！"  # ❌ name未定义           │
│                                                                  │
│  原因：在类的方法中访问实例属性，必须用 self.属性名。                  │
│  不写 self，Python会把它当作局部变量，而局部变量未赋值就会报错。       │
│                                                                  │
│  正确写法：                                                        │
│    def greet(self):                                              │
│        return f"你好，我是{self.name}！"  # ✅                     │
│                                                                  │
│  另一个常见变体：                                                   │
│    def set_name(self, name):                                     │
│        name = name  # ❌ 什么都没做，只是创建了同名的局部变量          │
│                                                                  │
│    def set_name(self, name):                                     │
│        self.name = name  # ✅ 正确赋值                             │
│                                                                  │
│  记忆口诀：                                                        │
│    "类的方法要访问自己属性，前面必定加 self"                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑3：AttributeError on None — 属性未初始化                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码：                                                        │
│    class Agent:                                                  │
│        def think(self, message):                                 │
│            self.history.append(message)  # ❌ AttributeError     │
│                                                                  │
│  原因：self.history 从未在 __init__ 中初始化，访问时就是 None。      │
│  在 None 上调用 .append() 会报错。                                 │
│                                                                  │
│  正确写法：                                                        │
│    def __init__(self):                                           │
│        self.history = []  # ✅ 先初始化为空列表                     │
│                                                                  │
│    def think(self, message):                                     │
│        self.history.append(message)  # ✅ 现在可以用了              │
│                                                                  │
│  另一个常见场景：                                                   │
│    agent = Agent()                                               │
│    agent.add_tool("search")  # ❌ add_tool方法不存在              │
│                                                                  │
│  检查：确认你在 __init__ 中初始化了这个属性，或者它被子类正确继承。     │
│                                                                  │
│  调试技巧：                                                        │
│    在 __init__ 中打印所有初始化的属性：                             │
│    def __init__(self):                                           │
│        print(f"初始化: name={name}, tools={tools}...")             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑4：继承时忘记调用 super().__init__()                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码：                                                        │
│    class QA_Agent(BaseAgent):                                    │
│        def __init__(self, name):                                 │
│            self.name = name  # 只初始化了name                      │
│            # ❌ 漏掉了父类的初始化：BaseAgent.__init__()            │
│                                                                  │
│        def answer(self):                                         │
│            return self.memory  # ❌ AttributeError: memory不存在  │
│                                                                  │
│  原因：BaseAgent的 __init__ 初始化了 self.memory = []，             │
│  但子类的 __init__ 覆盖了父类的，没有调用 super().__init__()。        │
│  结果就是子类的实例没有 memory 属性。                                │
│                                                                  │
│  正确写法：                                                        │
│    class QA_Agent(BaseAgent):                                    │
│        def __init__(self, name):                                 │
│            super().__init__(name)  # ✅ 先调用父类初始化            │
│            self.questions_answered = 0  # 再初始化子类特有属性       │
│                                                                  │
│  什么时候不需要 super().__init__？                                 │
│    当你想完全重写初始化逻辑，不继承父类的任何属性时。                  │
│    但这种情况很少见。                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑5：可变默认参数引起的共享状态问题                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码：                                                        │
│    class Agent:                                                  │
│        def __init__(self, memory=[]):  # ❌ 可变默认值            │
│            self.memory = memory                                  │
│                                                                  │
│    agent1 = Agent()                                              │
│    agent2 = Agent()                                              │
│    agent1.memory.append("hello")                                 │
│    print(agent2.memory)  # ['hello'] — agent1的操作影响了agent2！ │
│                                                                  │
│  原因：Python的可变默认值在函数定义时创建一次，所有调用共享同一个对象。  │
│  列表是mutable的，所以agent1和agent2的memory其实是同一个列表。       │
│                                                                  │
│  正确写法：                                                        │
│    def __init__(self, memory=None):  # 用 None 作为默认值          │
│        if memory is None:                                       │
│            memory = []  # 每次调用创建新列表                       │
│        self.memory = memory                                      │
│                                                                  │
│  或者用 dataclass 的 default_factory：                            │
│    from dataclasses import dataclass, field                      │
│                                                                  │
│    @dataclass                                                  │
│    class Agent:                                                  │
│        memory: List[str] = field(default_factory=list)          │
│                                                                  │
│  记忆口诀：                                                        │
│    "可变默认参数是魔鬼，None是安全牌"                                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
"""
