# Day 04：构建第一个 Q&A Bot — 用 OpenAI API 实现智能问答

**难度：** ⭐⭐ 入门  
**状态：** ✅ 就绪  
**学习时间：** 约 2.5 小时  
**所属周：** 第一周 · 基础铺垫  
**前置知识：** Day 01（Python 面向对象）、Day 02（HTTP 与 API 调用）

---

## 🎯 今日目标

学完今天之后，你将掌握：

1. **理解 Chat Completions API** 的请求-响应结构
2. **掌握三种消息角色**（system / user / assistant）的用法和区别
3. **实现多轮对话历史管理**，让 Bot 记住上下文
4. **处理 API Key 缺失**的情况，写出健壮的降级代码
5. **构建一个可以对话的 Q&A Bot**，带历史记录和 System Prompt

---

## 🧠 概念铺垫：为什么需要 Q&A Bot？

在进入代码之前，我们先理解一个根本问题：**Q&A Bot 和普通程序有什么区别？**

普通程序：输入 → 固定逻辑 → 确定输出  
Q&A Bot：输入（自然语言）→ AI 模型推理 → 概率性输出

关键区别在于「AI 模型推理」这一步。你不需要写 `if user_says == "你好": response = "你好！"`，你只需要给模型足够的信息（System Prompt + 对话历史），它就能理解用户意图并给出合理回复。

这就是**提示工程（Prompt Engineering）**的核心思想：**不要写死规则，而是给模型提供上下文。**

---

## 🧠 核心概念一：OpenAI Chat Completions API

### 什么是 API？

API（Application Programming Interface，应用编程接口）就像餐厅的服务员。你不需要直接冲进厨房（底层实现），只需要告诉服务员（API）你要什么，他就会帮你协调厨房做好后端给你端出来。

OpenAI API 就是这样一个接口：你发送一段文字（请求），OpenAI 的服务器运行 GPT 模型，返回一段文字（响应）。

### 认识 Chat Completions API

OpenAI 提供了两种主要 API：

| API | 用途 | 特点 |
|-----|------|------|
| **Completions API**（旧） | 补全文本，给一段话预测下一句 | 单轮，适合简单任务 |
| **Chat Completions API**（新） | 多轮对话，发送消息列表 | 支持上下文，更强大 |

今天我们使用 **Chat Completions API**，因为它天然支持对话历史，非常适合构建 Q&A Bot。

### API 调用结构解析

```python
from openai import OpenAI

client = OpenAI(api_key="sk-xxxx")  # 1. 创建客户端

response = client.chat.completions.create(   # 2. 发起请求
    model="gpt-3.5-turbo",                    # 3. 选择模型
    messages=[                                # 4. 消息列表（重点！）
        {"role": "system", "content": "你是小明的数学家教。"},
        {"role": "user", "content": "什么是勾股定理？"},
        {"role": "assistant", "content": "勾股定理是指..."},
        {"role": "user", "content": "举个好记的例子？"},
    ],
    max_tokens=500,        # 5. 最大回复 token 数（控制长度）
    temperature=0.7        # 6. 创造性参数（0=确定，1=随机）
)
```

**逐行解释：**

- `client = OpenAI(...)` — 实例化客户端，后续所有操作都通过这个 client
- `model="gpt-3.5-turbo"` — 使用的模型名称。常见选项：
  - `gpt-3.5-turbo`：便宜、快速，适合大多数场景
  - `gpt-4`：更聪明、更贵，适合复杂推理
  - `gpt-4-turbo`：4 的优化版，性价比更高
- `messages=[...]` — **消息列表**，这是 API 的核心，决定了 AI 如何理解上下文
- `max_tokens=500` — 限制 AI 回复的最大长度。每个模型有上下文窗口限制（4K/16K/128K tokens），这个参数防止 AI 说得太长
- `temperature=0.7` — 控制输出的「随机性」
  - `0.0`：每次输出完全确定，对于 Q&A 任务有时太低会导致重复
  - `0.7`：有创意但不胡说，适合大多数对话
  - `1.0+`：非常随机，可能跑题，适合需要「脑洞」的场景

### API 响应结构

```python
# response 是这样一个对象：
{
    "id": "chatcmpl-xxx",
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": "勾股定理是指在直角三角形中..."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 50,
        "completion_tokens": 120,
        "total_tokens": 170
    }
}
```

所以提取回复内容的代码是：
```python
answer = response.choices[0].message.content
```

注意 `choices[0]` 是因为 API 可能返回多个候选回复，我们取第一个。

---

## 🧠 核心概念二：三种消息角色详解

`messages` 列表中的每个元素都有 `role` 和 `content` 两个字段。`role` 决定这段话是谁说的，AI 会根据角色来决定如何回应。

### 1. system — 系统指令（设置 AI 的行为）

System Prompt 是你给 AI 的「人设卡」。它位于消息列表的最前面，对整个对话有效。

**为什么 system 角色很重要？**

想象你走进一家餐厅：
- 你直接坐下开吃 → 服务员不知道你点什么（相当于没有 system prompt）
- 你说「我是素食者，请给我素食菜单」 → 服务员会调整行为（相当于 system prompt）

同样，给 AI 一个好的 system prompt，它就能更准确地帮助你。

**system prompt 示例：**

```python
# 角色设定型
system_prompt = "你是一个专业的中文翻译，负责将英文翻译成流畅的中文。"

# 约束型
system_prompt = "你是一个严谨的代码审查助手。只指出问题，不直接给答案，引导用户自己思考。"

# 身份模拟型
system_prompt = "你是福尔摩斯，用他的风格和思维方式回答问题。逻辑严密，观察细致。"
```

**设计 System Prompt 的技巧：**

1. **明确身份**：告诉 AI 它是谁（"你是资深Python后端工程师"）
2. **设定边界**：告诉它不该做什么（"不要直接给完整代码，用提问引导"）
3. **提供背景**：给它必要的信息（"项目使用Flask框架，Python 3.11"）
4. **要求格式**：指定输出格式（"用表格展示结果"）

### 2. user — 用户输入

用户说的一切都是 `user` 角色。这是模型的「输入」。

注意：用户输入需要**实时添加**到消息列表中，而不是替换 system prompt。每次对话时，你需要把整个消息历史（包括 system + 之前的 user + assistant）一起发给 API。

### 3. assistant — AI 回复历史

这是最容易被忽略、但又至关重要的角色。

**为什么需要记录 assistant 回复？**

GPT 是一个**无状态**的模型。每次请求都是独立的——它不会「记得」上一次你问了什么。要让它理解上下文，你必须把**历史对话**也一起发送过去。

```python
# 错误做法：每次只发最新的用户问题
messages = [
    {"role": "user", "content": "什么是Python？"}
]
# AI 不知道你之前问过什么，无法联系上下文

# 正确做法：带上完整历史
messages = [
    {"role": "system", "content": "你是专业讲师。"},
    {"role": "user", "content": "什么是Python？"},
    {"role": "assistant", "content": "Python是一种高级编程语言..."},
    {"role": "user", "content": "它适合做什么？"},
    # ↑ AI 看到完整历史，知道「它」指的是Python
]
```

---

## 🧠 核心概念三：对话历史管理

### 为什么要管理历史？

1. **上下文连贯**：让 AI 理解「它」「这个」「上次说的」指什么
2. **节省成本**：每次请求都发送所有历史，token 消耗随对话增长
3. **避免超限**：GPT-3.5-turbo 的上下文窗口是 4K tokens（GPT-4 更大），超出就会报错

### 历史管理的常见策略

**策略一：保留全部历史（简单但昂贵）**
```python
self.messages.append({"role": "user", "content": question})
# 发送时带上 system + 全部历史
all_messages = [{"role": "system", "content": self.system_prompt}] + self.messages
```

**策略二：只保留最近 N 轮（节省成本，推荐）**
```python
# 只保留最近 6 条 user+assistant 对话（不含 system）
recent_history = self.messages[-6:]  # 3轮对话
all_messages = [{"role": "system", "content": self.system_prompt}] + recent_history
```

为什么是 `-6` 而不是 `-10`？因为每轮对话有 user 和 assistant 两条消息，6 条大约是 3 轮对话的量，对于大多数 Q&A 场景足够用了。

**策略三：摘要式历史（高级，今天不讲）**
当对话非常长时，可以定期用另一个 API 调用把历史「压缩」成摘要，节省 token。

---

## 🧠 核心概念四：健壮的错误处理

API 调用可能失败，常见原因：

| 错误类型 | 原因 | 处理方式 |
|---------|------|---------|
| `AuthenticationError` | API Key 错误或失效 | 检查 Key 是否正确 |
| `RateLimitError` | 请求太快，超出配额 | 等待后重试，加延时 |
| `InvalidRequestError` | 参数格式错误或超限 | 检查 messages 格式 |
| `APIConnectionError` | 网络连接问题 | 检查网络，重试 |

对于学习阶段最常见的「没有设置 API Key」的情况，我们应该给出友好的提示，而不是一个冷冰冰的异常：

```python
def ask(self, question: str) -> str:
    if not self.client:
        return "⚠️ 未检测到 OPENAI_API_KEY，请先设置环境变量。"
    
    try:
        # API 调用
        response = self.client.chat.completions.create(...)
        return response.choices[0].message.content
    except openai.RateLimitError:
        return "⚠️ 请求过于频繁，请稍后再试。"
    except openai.APIError as e:
        return f"⚠️ API 错误：{e}"
```

---

## 💻 代码实现：完整的 Q&A Bot

现在我们来实现一个功能完整的 Q&A Bot 类。

### 项目结构

```
day-04-qa-bot/
├── README.md       # 本文档
├── code.py         # Q&A Bot 核心代码
└── demo.html       # 浏览器端交互演示
```

### 核心代码（code.py）

```python
"""
Day 04: 构建第一个 Q&A Bot — OpenAI API 实现

本模块实现了一个支持多轮对话的问答 Bot，特性包括：
- System Prompt 自定义
- 对话历史自动管理
- API Key 缺失时优雅降级
- 多轮上下文理解

运行方式：
    $ pip install openai
    $ export OPENAI_API_KEY=sk-your-key-here
    $ python code.py

作者：AI Agent 课程
版本：1.0.0
"""

import os
import sys
from typing import List, Optional

import openai
from openai import OpenAI


# ============================================================================
# 辅助函数
# ============================================================================

def load_api_key() -> Optional[str]:
    """
    从环境变量加载 OpenAI API Key。

    优先级：OPENAI_API_KEY > OPENAI_KEY > ANTHROPIC_API_KEY（备用）

    Returns:
        API Key 字符串，如果未设置则返回 None
    """
    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")
    if key and key != "YOUR_API_KEY" and not key.startswith("sk-your"):
        return key
    return None


def print_banner():
    """打印启动横幅"""
    banner = """
    ╔══════════════════════════════════════════════════╗
    ║          Day 04: Q&A Bot with OpenAI             ║
    ║          构建你的第一个智能问答 Agent             ║
    ╚══════════════════════════════════════════════════╝
    """
    print(banner)


def print_separator():
    """打印分隔线"""
    print("─" * 56)


# ============================================================================
# QABot 核心类
# ============================================================================

class QABot:
    """
    基于 OpenAI GPT 的智能问答 Bot。

    支持功能：
    - 自定义 System Prompt（设置 AI 人设）
    - 多轮对话历史自动管理
    - Token 用量统计
    - API 错误自动处理
    - Demo 模式（无 API Key 时降级）

    使用示例：
        bot = QABot(system_prompt="你是一个Python导师")
        response = bot.ask("什么是列表推导式？")
        print(response)
    """

    # 类级别的默认配置
    DEFAULT_MODEL = "gpt-3.5-turbo"
    DEFAULT_MAX_TOKENS = 500
    DEFAULT_TEMPERATURE = 0.7
    DEFAULT_HISTORY_KEEP = 10  # 保留最近 N 轮

    def __init__(
        self,
        name: str = "QA助手",
        system_prompt: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
        history_keep: int = DEFAULT_HISTORY_KEEP,
        api_key: Optional[str] = None,
    ):
        """
        初始化 QABot。

        Args:
            name: Bot 的名字，用于默认 System Prompt
            system_prompt: 自定义 System Prompt，为 None 时使用默认
            model: 使用的 GPT 模型
            max_tokens: 最大回复 token 数
            temperature: 创造性参数 (0.0 - 1.0)
            history_keep: 保留的最近对话轮数
            api_key: API Key，为 None 时从环境变量加载
        """
        self.name = name
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.history_keep = history_keep

        # 构建 System Prompt
        if system_prompt:
            self.system_prompt = system_prompt
        else:
            self.system_prompt = (
                f"你是一个有帮助、知识渊博的AI助手，名叫{self.name}。"
                f"你的回答应该清晰、准确、有条理。"
                f"如果不知道答案，诚实地说你不知道，不要编造。"
            )

        # 加载 API Key
        self.api_key = api_key or load_api_key()
        self.client: Optional[OpenAI] = None

        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
            print(f"[✅] API Key 已加载，使用模型: {self.model}")
        else:
            print("[⚠️ ] 未检测到 API Key，进入 Demo 模式")
            print("      设置环境变量 OPENAI_API_KEY 即可启用真实 AI")
            print()

        # 对话历史（不含 system，每次 ask 后追加 user + assistant）
        self.messages: List[dict] = []

        # 统计
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0

    # ------------------------------------------------------------------------
    # 公开方法
    # ------------------------------------------------------------------------

    def ask(self, question: str) -> str:
        """
        发送一个问题，获取 AI 的回答。

        Args:
            question: 用户的问题

        Returns:
            AI 的回答字符串（Demo 模式下返回模拟回答）
        """
        # Demo 模式：不调用 API，返回模拟回答
        if not self.client:
            return self._demo_answer(question)

        # 将用户消息加入历史
        self.messages.append({"role": "user", "content": question})

        try:
            # 构建完整的消息列表（system + 历史）
            all_messages = [{"role": "system", "content": self.system_prompt}]
            all_messages.extend(self._get_trimmed_history())

            # 调用 OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=all_messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )

            # 提取回答
            answer = response.choices[0].message.content

            # 记录 token 用量
            if response.usage:
                self.total_prompt_tokens += response.usage.prompt_tokens
                self.total_completion_tokens += response.usage.completion_tokens

            # 将助手回答加入历史
            self.messages.append({"role": "assistant", "content": answer})

            return answer

        except openai.RateLimitError:
            error_msg = "⚠️ 请求频率超限，请稍后再试。"
            self.messages.pop()  # 移除刚加入的用户消息
            return error_msg

        except openai.AuthenticationError:
            self.messages.pop()
            return "⚠️ API Key 无效，请检查 OPENAI_API_KEY 是否正确。"

        except openai.APIError as e:
            self.messages.pop()
            return f"⚠️ OpenAI API 错误：{e}"

        except Exception as e:
            self.messages.pop()
            return f"⚠️ 未知错误：{e}"

    def reset(self):
        """
        重置对话历史（清除所有 user/assistant 消息）。

        System Prompt 保持不变。
        """
        cleared = len(self.messages) // 2  # 每轮2条（user + assistant）
        self.messages = []
        print(f"[🔄] 对话历史已重置（清除了 {cleared} 轮对话）")

    def stats(self) -> str:
        """
        返回 Token 用量统计。

        Returns:
            格式化的统计字符串
        """
        total = self.total_prompt_tokens + self.total_completion_tokens
        return (
            f"📊 Token 用量统计\n"
            f"   Prompt Tokens:     {self.total_prompt_tokens:>8,}\n"
            f"   Completion Tokens: {self.total_completion_tokens:>8,}\n"
            f"   Total Tokens:      {total:>8,}"
        )

    def set_system_prompt(self, prompt: str):
        """
        动态修改 System Prompt。

        Args:
            prompt: 新的 System Prompt
        """
        self.system_prompt = prompt
        print(f"[✏️ ] System Prompt 已更新")

    # ------------------------------------------------------------------------
    # 私有方法
    # ------------------------------------------------------------------------

    def _get_trimmed_history(self) -> List[dict]:
        """
        获取裁剪后的历史记录。

        为防止超出上下文窗口，只保留最近 N 条消息。
        """
        if len(self.messages) <= self.history_keep:
            return self.messages
        return self.messages[-self.history_keep:]

    def _demo_answer(self, question: str) -> str:
        """
        Demo 模式下的模拟回答。

        当没有 API Key 时，根据关键词返回预设回答。
        """
        q = question.lower().strip()

        # 预设问答库
        demo_qa = {
            "什么是ai": "AI（人工智能）是让计算机具有人类智能的技术，包括学习、推理、感知等能力。",
            "什么是python": "Python 是一种高级编程语言，语法简洁易懂，适合初学者入门，广泛用于 Web 开发、数据分析、AI 等领域。",
            "什么是api": "API（应用编程接口）是一组定义好的规则，让不同软件之间可以相互通信。比如 OpenAI API 让你可以调用 GPT 模型。",
            "你好": f"你好！我是 {self.name}，有什么我可以帮你的吗？",
            "你是谁": f"我是 {self.name}，一个基于 OpenAI GPT 的智能问答助手。",
            "什么是flask": "Flask 是一个轻量级的 Python Web 框架，简洁灵活，适合快速构建 Web 应用和 API 服务。",
            "怎么部署": "部署是将你的应用发布到云服务器，让任何人都能访问。常用平台有 Railway、Render、Vercel 等。",
        }

        # 精确匹配
        if q in demo_qa:
            return f"[Demo模式] {demo_qa[q]}\n\n💡 设置 OPENAI_API_KEY 环境变量即可获得真实 AI 回答。"

        # 关键词匹配
        if any(kw in q for kw in ["python", "编程", "代码"]):
            return f"[Demo模式] 关于「{question}」：Python 是一门很棒的编程语言！如果你有具体的 Python 问题，设置 API Key 后我可以给你详细解答。\n\n💡 设置 OPENAI_API_KEY 环境变量即可获得真实 AI 回答。"
        if any(kw in q for kw in ["ai", "人工智能", "agent"]):
            return f"[Demo模式] AI Agent 是能感知环境、做出决策并执行动作的智能系统。它比普通 AI 更进一步，可以主动行动而非只是回答问题。\n\n💡 设置 OPENAI_API_KEY 环境变量即可获得真实 AI 回答。"
        if any(kw in q for kw in ["部署", "deploy", "railway", "render"]):
            return f"[Demo模式] 部署是将代码发布到云服务器的过程。Railway 和 Render 是两个流行的部署平台，支持从 GitHub 自动部署。\n\n💡 设置 OPENAI_API_KEY 环境变量即可获得真实 AI 回答。"

        # 默认回复
        return (
            f"[Demo模式] 你问：「{question}」\n"
            f"这是一个有趣的问题！Demo 模式只能回答预设问题。\n"
            f"💡 设置 OPENAI_API_KEY 环境变量，我就能用 GPT 回答你的任何问题！"
        )


# ============================================================================
# 命令行交互界面
# ============================================================================

def run_interactive():
    """
    运行交互式对话。
    """
    print_banner()

    # 选择系统提示词
    print("请选择 Bot 的人设：")
    print("  [1] 默认助手（通用）")
    print("  [2] Python 导师")
    print("  [3] 技术文档助手")
    print("  [4] 自定义人设")

    choice = input("\n请输入选项 [1-4，默认1]: ").strip() or "1"

    prompts = {
        "1": None,  # 使用默认
        "2": "你是一个经验丰富、耐心细致的 Python 编程导师。你的任务是帮助学生理解 Python 概念，通过提问引导他们自己找到答案，而不是直接给答案。擅长把复杂概念用简单例子解释。",
        "3": "你是一个严谨的技术文档助手，擅长用清晰、简洁、准确的语言解释技术概念。你的回答应该包含代码示例和最佳实践。",
    }

    if choice == "4":
        custom = input("请输入自定义 System Prompt: ").strip()
        bot = QABot(system_prompt=custom or None)
    else:
        bot = QABot(system_prompt=prompts.get(choice, None))

    print_separator()
    print("💬 开始对话（输入 'quit' 退出，'reset' 清空历史，'stats' 查看用量）")
    print_separator()

    while True:
        try:
            user_input = input(f"\n👤 你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 再见！")
            break

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "退出", "q"]:
            print("\n👋 再见！")
            print(bot.stats())
            break

        if user_input.lower() in ["reset", "重置", "clear"]:
            bot.reset()
            continue

        if user_input.lower() in ["stats", "统计", "用量"]:
            print(bot.stats())
            continue

        print(f"\n🤖 {bot.name}: ", end="", flush=True)
        answer = bot.ask(user_input)
        print(answer)


# ============================================================================
# 单次问答演示
# ============================================================================

def run_demo():
    """
    运行单次问答演示（展示 API 调用）。
    """
    print_banner()
    print("📝 单次问答演示\n")

    bot = QABot(name="小明")

    demo_questions = [
        "什么是 AI Agent？",
        "Python 中的列表和元组有什么区别？",
        "你好！",
    ]

    for q in demo_questions:
        print_separator()
        print(f"问: {q}")
        print(f"答: {bot.ask(q)}")
        print()

    print_separator()
    print(bot.stats())


# ============================================================================
# 主入口
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Day 04: Q&A Bot with OpenAI")
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="启动交互式对话模式"
    )
    parser.add_argument(
        "--demo", "-d",
        action="store_true",
        help="运行单次问答演示"
    )
    parser.add_argument(
        "--question", "-q",
        type=str,
        help="直接传入一个问题并打印回答"
    )

    args = parser.parse_args()

    if args.question:
        # 单问题模式
        bot = QABot()
        print(bot.ask(args.question))
    elif args.interactive:
        # 交互模式
        run_interactive()
    else:
        # 默认：演示模式
        run_demo()
```

---

## 🧪 扩展练习

学完基础内容后，尝试以下扩展：

### 练习 1：实现 Token 预算控制

修改 `QABot`，添加 token 预算功能。当累计 token 超过某个阈值时，自动压缩或重置历史：

```python
MAX_TOTAL_TOKENS = 3000  # 超过此值就提示清理

def ask(self, question: str) -> str:
    # ... 原有逻辑 ...
    total = self.total_prompt_tokens + self.total_completion_tokens
    if total > MAX_TOTAL_TOKENS:
        print("⚠️ Token 用量较大，建议输入 'reset' 清空历史")
    # ...
```

### 练习 2：实现流式输出

GPT API 支持流式响应（一个字一个字地返回），让回答看起来像「打字机」效果：

```python
stream = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[...],
    stream=True  # 开启流式
)
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

### 练习 3：添加温度调节

修改代码，让用户可以在运行时调整 `temperature`：

```
用户输入: /temperature 0.9
→ 设置 temperature = 0.9，下一次回答会更具创造性
```

---

## 🔍 常见错误排查

| 错误信息 | 原因 | 解决方法 |
|---------|------|---------|
| `openai.AuthenticationError` | API Key 格式错误 | 确认 Key 以 `sk-` 开头 |
| `openai.RateLimitError` | 请求太快 | 加延时，或升级账户配额 |
| `context_length_exceeded` | 对话太长超出限制 | 减少 `history_keep` 或使用 16K 模型 |
| `BadRequestError: model not found` | 模型名称错误 | 检查 model 参数 |
| `API Connection Error` | 网络问题 | 检查代理设置 |

---

## 📚 今日总结

今天我们学习了：

1. **OpenAI Chat Completions API**：发送消息列表，获取 AI 回复
2. **三种消息角色**：system（设定 AI 行为）、user（用户输入）、assistant（AI 回复历史）
3. **对话历史管理**：通过保留历史消息，让 AI 理解上下文
4. **健壮错误处理**：优雅处理 API Key 缺失和各种异常
5. **Demo 模式**：没有 API Key 时也能运行和演示

**Day 04 关键代码模式：**

```python
# 1. 创建客户端
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# 2. 发送请求
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "你是一个有帮助的助手。"},
        {"role": "user", "content": "什么是API？"}
    ]
)

# 3. 提取回复
answer = response.choices[0].message.content
```

明天我们将把这个 Q&A Bot 包装成 **Flask Web 应用**，让任何人都可以通过浏览器与它对话！

---

## 📌 参考链接

- [OpenAI API 官方文档](https://platform.openai.com/docs/api-reference)
- [Chat Completions Guide](https://platform.openai.com/docs/guides/gpt/chat-completions-api)
- [Token 计算器](https://platform.openai.com/tokenizer)
- [API 错误代码参考](https://help.openai.com/en/articles/6891829-error-codes)


---

## 🐛 常见问题与解决方案

### 1. API Key 不正确或为空
**问题:** `AuthenticationError` 或 `Error code: 401`

**原因:** 环境变量 `OPENAI_API_KEY` 未设置或设置了错误的 key。

**解决:**
```bash
# 检查是否设置
echo $OPENAI_API_KEY

# 正确设置（不要有引号）
export OPENAI_API_KEY=sk-xxxx
```

**KEY INSIGHT:** 很多初学者会用 `export OPENAI_API_KEY="sk-xxx"` —— 引号会把这个字符串本身当作key的一部分，导致认证失败。

---

### 2. 上下文长度超出限制（context length exceeded）
**问题:** `Maximum context length exceeded` 错误

**原因:** 对话历史越来越长，超出了模型的上下文窗口。

**解决:** 实现历史截断策略：
```python
def trim_history(history, max_tokens=3500):
    while calculate_tokens(history) > max_tokens:
        history.pop(0)  # 删除最早的对话
    return history
```

---

### 3. Demo模式下误以为是真的AI回复
**问题:** 学员在Demo模式看到回复，误以为是GPT在回答。

**解决:** 明确区分两种模式：
```python
if os.getenv("OPENAI_API_KEY"):
    response = call_openai_api(message)
else:
    response = "[Demo] 请设置 OPENAI_API_KEY 以连接真实AI"
```

---

### 4. 多轮对话中Bot丢失上下文
**问题:** Bot记不住之前的对话内容。

**原因:** 每次API调用没有把历史消息一起发送。

**解决:** 确保每次调用都发送完整的消息历史：
```python
messages = [{"role": "system", "content": "你是一个有帮助的助手"}]
messages.append({"role": "user", "content": user_input})
response = client.chat.completions.create(messages=messages)
messages.append({"role": "assistant", "content": response})
```

---

### 5. 温度设置导致回复不稳定
**问题:** 同样的问题，Bot每次回答都不一样。

**解决:** 如果你需要稳定可复现的答案，设置 `temperature=0.0`：
```python
client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    temperature=0.0
)
```


---

## ✅ 验收标准

完成今日学习后，你应能满足以下所有标准：

### 基础理解
- [ ] 能解释 `system`、`user`、`assistant` 三种消息角色的作用
- [ ] 能说明什么是 `context window`（上下文窗口）和它对开发的影响
- [ ] 能解释 `temperature` 参数对AI输出有什么影响

### 代码能力
- [ ] 能独立实现一个带对话历史的 `QABot` 类
- [ ] 能正确处理 API Key 缺失的情况（Demo 降级）
- [ ] 能实现多轮对话（发送历史 + 接收回复 + 保存历史）

### 运行验证
- [ ] `python code.py` 不报错（即使在 Demo 模式）
- [ ] 设置 `OPENAI_API_KEY` 后，Bot 能回答真实问题
- [ ] 多轮对话中，Bot 能记住之前的问题（不是每轮都当全新问题）

### 进阶挑战
- [ ] 能实现对话历史的滑动窗口（只保留最近 N 条）
- [ ] 能实现 Token 数量估算，防止超出 context limit
- [ ] 能添加流式输出（streaming），让回复逐字显示
