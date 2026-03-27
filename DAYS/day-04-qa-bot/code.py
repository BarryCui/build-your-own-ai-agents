"""
Day 04: 构建第一个 Q&A Bot — OpenAI API 实现

本模块实现了一个支持多轮对话的问答 Bot，特性包括：
- System Prompt 自定义
- 对话历史自动管理
- API Key 缺失时优雅降级
- 多轮上下文理解
- Token 用量统计
- 多种运行模式

运行方式：
    $ pip install openai
    $ export OPENAI_API_KEY=sk-your-key-here
    $ python code.py                    # 演示模式（回答几个示例问题）
    $ python code.py -i                 # 交互模式（持续对话）
    $ python code.py -q "什么是Python"  # 单问题模式

作者：AI Agent 课程
版本：1.0.0
"""

import os
import sys
from typing import List, Optional

import openai
from openai import OpenAI


# ============================================================================
# 常量定义
# ============================================================================

DEFAULT_MODEL = "gpt-3.5-turbo"
DEFAULT_MAX_TOKENS = 500
DEFAULT_TEMPERATURE = 0.7
DEFAULT_HISTORY_KEEP = 10

BANNER = """
╔══════════════════════════════════════════════════════╗
║           Day 04: Q&A Bot with OpenAI API            ║
║           构建你的第一个智能问答 Agent                 ║
╚══════════════════════════════════════════════════════╝
"""

DEMO_QA = {
    # 精确匹配的问答
    "什么是ai": "AI（人工智能）是让计算机具有人类智能的技术，包括学习、推理、感知等能力。AI Agent 则更进一步——它不仅能回答问题，还能根据理解自主执行动作。",
    "什么是python": "Python 是一种高级编程语言，语法简洁、易读易学。它广泛应用于 Web 开发、数据分析、人工智能、科学计算等领域。",
    "什么是api": "API（应用编程接口）是一组定义好的规则和协议，让不同软件之间可以相互通信和调用功能。就像餐厅菜单——你点菜，服务员帮你安排后厨。",
    "什么是flask": "Flask 是一个轻量级的 Python Web 框架，核心简单但扩展性强。它不像 Django 那样大而全，适合快速构建小型 Web 应用和 REST API。",
    "什么是gpt": "GPT（Generative Pre-trained Transformer）是 OpenAI 开发的大语言模型，通过预训练和微调学会了理解和生成人类语言，能够回答问题、写文章、写代码等。",
    "你好": None,  # 动态处理
    "你是谁": None,  # 动态处理
    # 关键词匹配用
    "列表": "Python 列表（list）是一种有序、可变的数据结构，用方括号定义，如 [1, 2, 3]。与之对比，元组（tuple）用圆括号定义且不可变。列表支持添加、删除、切片等操作。",
    "字典": "Python 字典（dict）是一种键值对（key-value）数据结构，用花括号定义，如 {'name': 'Tom', 'age': 20}。通过键可以快速查找对应的值，查找效率为 O(1)。",
    "循环": "Python 循环有两种：for 循环适合遍历序列（列表、字符串等），while 循环适合在条件为真时持续执行。注意避免死循环，记得设置正确的退出条件！",
}


# ============================================================================
# 辅助函数
# ============================================================================

def load_api_key() -> Optional[str]:
    """
    从环境变量加载 OpenAI API Key。

    支持多个环境变量名，按优先级尝试：
    1. OPENAI_API_KEY（标准名称）
    2. OPENAI_KEY（部分平台使用）
    3. API_KEY（通用名称）

    Returns:
        API Key 字符串，如果未设置或为占位符则返回 None
    """
    for env_name in ["OPENAI_API_KEY", "OPENAI_KEY", "API_KEY"]:
        key = os.environ.get(env_name)
        if key:
            # 过滤掉明显的占位符
            if key not in ("YOUR_API_KEY", "sk-your-key", "sk-placeholder", ""):
                return key
    return None


def count_tokens(text: str) -> int:
    """
    粗略估算文本的 token 数量。

    经验法则：英文约 4 字符 = 1 token，中文约 1-2 字符 = 1 token。
    这是粗略估算，用于教学目的。实际应使用 tiktoken 库精确计算。

    Args:
        text: 待估算的文本

    Returns:
        估算的 token 数量
    """
    # 简单估算：按字符数除以 4（英文）和除以 2（中文）取平均
    english_chars = sum(1 for c in text if ord(c) < 128)
    chinese_chars = len(text) - english_chars
    return english_chars // 4 + chinese_chars // 2


def format_tokens(num: int) -> str:
    """格式化数字为千分位字符串"""
    return f"{num:,}"


def print_separator(char: str = "─", width: int = 60):
    """打印分隔线"""
    print(char * width)


# ============================================================================
# QABot 核心类
# ============================================================================

class QABot:
    """
    基于 OpenAI GPT 的智能问答 Bot。

    特性：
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
            model: 使用的 GPT 模型（如 gpt-3.5-turbo, gpt-4）
            max_tokens: 最大回复 token 数
            temperature: 创造性参数 (0.0 = 确定, 1.0 = 随机)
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
                f"适当使用代码示例来解释技术概念。"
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

        # 对话历史（不含 system，每次 ask 后追加 user + assistant）
        self.messages: List[dict] = []

        # 统计
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.question_count = 0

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
        self.question_count += 1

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
            self.messages.pop()
            return "⚠️ 请求频率超限（Rate Limit），请稍后再试。如果频繁遇到此错误，可以升级您的 OpenAI 账户配额。"

        except openai.AuthenticationError:
            self.messages.pop()
            return "⚠️ API Key 验证失败，请检查 OPENAI_API_KEY 是否正确且未过期。"

        except openai.APIError as e:
            self.messages.pop()
            return f"⚠️ OpenAI API 错误：{e}"

        except Exception as e:
            self.messages.pop()
            return f"⚠️ 未知错误：{type(e).__name__}: {e}"

    def ask_stream(self, question: str):
        """
        流式版本的 ask，流式返回 AI 的回答。

        适用于需要实时显示打字效果的场景。

        Args:
            question: 用户的问题

        Yields:
            逐字返回 AI 的回答片段
        """
        if not self.client:
            yield from self._demo_answer(question)
            return

        self.messages.append({"role": "user", "content": question})

        try:
            all_messages = [{"role": "system", "content": self.system_prompt}]
            all_messages.extend(self._get_trimmed_history())

            stream = self.client.chat.completions.create(
                model=self.model,
                messages=all_messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                stream=True,
            )

            full_answer = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    token = chunk.choices[0].delta.content
                    full_answer += token
                    yield token

            self.messages.append({"role": "assistant", "content": full_answer})

        except Exception as e:
            self.messages.pop()
            yield f"⚠️ 错误：{e}"

    def reset(self):
        """
        重置对话历史。

        清除所有 user/assistant 消息，System Prompt 保持不变。
        同时重置 token 统计。
        """
        cleared_rounds = len(self.messages) // 2
        self.messages = []
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.question_count = 0
        return f"对话历史已重置（清除了 {cleared_rounds} 轮对话）"

    def stats(self) -> str:
        """
        返回 Token 用量统计。

        Returns:
            格式化的统计字符串
        """
        total = self.total_prompt_tokens + self.total_completion_tokens
        return (
            f"📊 Token 用量统计\n"
            f"   问题次数:         {self.question_count:>8}\n"
            f"   Prompt Tokens:    {format_tokens(self.total_prompt_tokens):>8}\n"
            f"   Completion Tokens:{format_tokens(self.total_completion_tokens):>8}\n"
            f"   Total Tokens:     {format_tokens(total):>8}"
        )

    def set_system_prompt(self, prompt: str):
        """动态修改 System Prompt"""
        self.system_prompt = prompt
        return "System Prompt 已更新"

    def get_history(self) -> List[dict]:
        """返回当前对话历史（不含 system prompt）"""
        return self.messages.copy()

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
        hint = "\n\n💡 提示：设置 OPENAI_API_KEY 环境变量即可获得 GPT 的真实智能回答！"

        # 动态处理
        if q == "你好":
            return f"[Demo] 你好！我是 {self.name}，有什么我可以帮你的吗？{hint}"
        if q == "你是谁" or q == "who are you":
            return f"[Demo] 我是 {self.name}，一个基于 OpenAI GPT 的智能问答助手。在 Demo 模式下，我只能回答一些预设问题。{hint}"

        # 精确匹配
        if q in DEMO_QA and DEMO_QA[q]:
            return f"[Demo模式]\n{DEMO_QA[q]}{hint}"

        # 关键词匹配
        keyword_responses = [
            (["python", "编程", "code", "代码"], f"关于「{question}」——Python 是一门很棒的编程语言！它语法简洁、生态丰富，是 AI 和 Web 开发的首选语言之一。"),
            (["ai", "人工智能", "agent", "机器学习", "deep learning"], f"关于「{question}」——AI Agent 是能感知环境、做出决策并执行动作的智能系统，它比普通 AI 更进一步，具备自主行动能力。"),
            (["部署", "deploy", "railway", "render", "服务器", "server"], f"关于「{question}」——部署是将代码发布到云服务器的过程。Railway 和 Render 是两个流行的平台，支持从 GitHub 自动部署。"),
            (["api", "接口", "请求", "http", "rest"], f"关于「{question}」——API 是应用程序接口，是不同软件之间通信的桥梁。HTTP API 最为常见，通过请求-响应模式工作。"),
            (["什么是", "what is", "解释", "讲解"], f"[Demo模式]\n这是一个很好的概念性问题！{hint}"),
        ]

        for keywords, response in keyword_responses:
            if any(kw in q for kw in keywords):
                return f"{response}{hint}"

        # 默认回复
        return (
            f"[Demo模式]\n"
            f"你问：「{question}」\n\n"
            f"在 Demo 模式下，我只能回答预设问题。\n"
            f"请尝试问一些关于 Python、AI、API、Flask 等话题的问题。\n"
            f"{hint}"
        )


# ============================================================================
# 命令行交互界面
# ============================================================================

def run_interactive():
    """
    启动交互式对话界面。

    用户可以持续输入问题，Bot 实时回答。
    支持特殊命令：quit(退出)、reset(清空历史)、stats(查看用量)。
    """
    print(BANNER)

    # 选择系统提示词
    print("\n🤖 请选择 Bot 的人设：")
    print("  [1] 默认助手（通用）")
    print("  [2] Python 导师（引导式教学）")
    print("  [3] 技术文档助手（严谨风格）")
    print("  [4] Python 导师（直接给答案）")
    print("  [5] 自定义人设")

    choice = input("\n请输入选项 [1-5，默认1]: ").strip() or "1"

    presets = {
        "1": None,  # 使用默认
        "2": "你是一个经验丰富、耐心细致的 Python 编程导师。你的教学风格是苏格拉底式——通过提问引导学生自己思考，而不是直接给答案。用温和鼓励的语气。",
        "3": "你是一个严谨的技术文档助手，擅长用清晰、简洁、准确的语言解释技术概念。回答包含定义、原理、最佳实践和代码示例。",
        "4": "你是一个热情的 Python 讲师，喜欢通过实际代码示例来解释概念，直接给出完整可运行的代码，但也会解释为什么这样写。",
    }

    if choice == "5":
        custom = input("请输入自定义 System Prompt: ").strip()
        bot = QABot(system_prompt=custom or None)
    else:
        bot = QABot(system_prompt=presets.get(choice, None))

    print_separator()
    print(f"💬 开始对话（输入 'quit' 退出，'reset' 清空历史，'stats' 查看用量）")
    print_separator()

    while True:
        try:
            user_input = input(f"\n👤 你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 再见！")
            break

        if not user_input:
            continue

        cmd = user_input.lower()
        if cmd in ["quit", "exit", "退出", "q"]:
            print("\n👋 再见！")
            print()
            print(bot.stats())
            break

        if cmd in ["reset", "重置", "clear"]:
            print(f"🤖 {bot.name}: {bot.reset()}")
            continue

        if cmd in ["stats", "统计", "用量"]:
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
    运行单次问答演示。

    展示 Bot 对多个示例问题的回答，包括 API 调用和 Demo 模式。
    """
    print(BANNER)
    print("📝 单次问答演示\n")

    bot = QABot(name="小明")

    demo_questions = [
        "什么是 AI Agent？",
        "Python 中的列表和元组有什么区别？",
        "你好！",
        "你能帮我写一个快速排序吗？",
        "什么是 REST API？",
    ]

    for i, q in enumerate(demo_questions, 1):
        print_separator()
        print(f"问题 {i}: {q}")
        print(f"回答: {bot.ask(q)}")
        print()

    print_separator()
    print("\n📊 最终统计：")
    print(bot.stats())


# ============================================================================
# 主入口
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Day 04: Q&A Bot with OpenAI API — 构建你的第一个智能问答 Agent"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="启动交互式对话模式"
    )
    parser.add_argument(
        "--demo", "-d",
        action="store_true",
        help="运行单次问答演示（默认）"
    )
    parser.add_argument(
        "--question", "-q",
        type=str,
        help="直接传入一个问题并打印回答"
    )
    parser.add_argument(
        "--name", "-n",
        type=str,
        default="QA助手",
        help="Bot 的名字"
    )
    parser.add_argument(
        "--temperature", "-t",
        type=float,
        default=DEFAULT_TEMPERATURE,
        help=f"创造性参数 (0.0-1.0，默认 {DEFAULT_TEMPERATURE})"
    )

    args = parser.parse_args()

    if args.question:
        # 单问题模式
        bot = QABot(name=args.name, temperature=args.temperature)
        print(bot.ask(args.question))
    elif args.interactive:
        # 交互模式
        run_interactive()
    else:
        # 默认：演示模式
        run_demo()
