# CURRICULUM.md — AI Agent开发者21天修炼
## 详细课程大纲

---

## 导航指南

本课程分为三周，每周有明确的主题和交付物。以下是大纲总览：

```
📅 21天课程地图

Week 1: 打下基础
  Day  1: Python面向对象 — Agent的数据结构基础
  Day  2: HTTP与API调用 — Agent如何与外界对话
  Day  3: JSON与数据处理 — Agent的"读心术"
  Day  4: 构建Q&A Bot — 让AI回答问题
  Day  5: 对话界面完善 — 多轮对话初体验
  Day  6: 第一次部署 — 把Bot跑在云上
  Day  7: 部署深化 — 调试、监控、域名绑定

Week 2: 核心能力
  Day  8: Tool Agent理论 — 什么是工具，为什么需要工具
  Day  9: Tool Agent实战 — 自己动手写工具
  Day 10: Memory Agent理论 — Agent的记忆体系
  Day 11: Memory Agent实战 — 用向量数据库实现RAG
  Day 12: Browser Agent — 让Agent上网
  Day 13: Browser Agent深化 — 自动化网页操作
  Day 14: 🏆 中场项目 — 组合研究助手

Week 3: 独立项目 + 上线
  Day 15: 项目启动 — 选择你的毕业项目
  Day 16: 项目开发 — 核心功能实现
  Day 17: 项目整合 — 工具+记忆+浏览器组合
  Day 18: Docker容器化 — 打包你的应用
  Day 19: 生产部署 — Nginx、云服务器、域名
  Day 20: 性能优化 — 跑得更快、更稳
  Day 21: 🎓 毕业典礼 — 成果分享与下一步
```

---

# Week 1：打下基础

## "从0到1，跑通你的第一个Agent"

**本周主题：** 你来的时候可能只会写Python脚本，本周结束时你能调用AI API、能构建对话Bot、能把它部署到网上。

**本周隐喻：** 建造房子之前，先把砖头准备好。

---

## Day 1：Python面向对象 — Agent的数据结构基础

### 🎯 今日目标
理解面向对象在AI Agent开发中的核心作用：Agent = "有脑子（类）+ 能行动（方法）+ 记得事（属性）"

### 📖 核心概念

**什么是类，什么是对象？**
```python
# 类是蓝图，对象是按蓝图造出来的具体实例
class Dog:
    def __init__(self, name, breed):  # 初始化：每只狗都有名字和品种
        self.name = name
        self.breed = breed
    
    def bark(self):                     # 方法：狗能叫
        return f"{self.name} says Woof!"

# 创建一只具体的狗
my_dog = Dog("旺财", "金毛")
print(my_dog.bark())  # 输出：旺财 says Woof!
```

**为什么Agent要用类来写？**
```python
class SimpleAgent:
    def __init__(self, name, api_key):
        self.name = name           # Agent的身份
        self.api_key = api_key     # Agent的工具（API密钥）
        self.conversation_history = []  # Agent的记忆
    
    def think(self, user_input):
        """Agent思考用户输入"""
        # 把输入存进记忆
        self.conversation_history.append({"role": "user", "content": user_input})
        
        # 调用API获取回复（明天学）
        response = self.call_api()
        
        # 把回复也存进记忆
        self.conversation_history.append({"role": "assistant", "content": response})
        return response
```

### 🔧 代码任务

**任务1：** 创建你的第一个Agent类
```python
# 文件：my_agent.py
class WeatherAgent:
    """一个能查天气的简单Agent"""
    
    def __init__(self, city):
        self.city = city
        self.history = []
    
    def ask(self, question):
        self.history.append(f"你: {question}")
        # 模拟Agent回复（明天接真实API）
        reply = f"你好！我是{self.city}的天气Agent。你问我：{question}"
        self.history.append(f"Agent: {reply}")
        return reply
    
    def show_history(self):
        return "\n".join(self.history)

# 运行
agent = WeatherAgent("北京")
print(agent.ask("今天天气怎么样？"))
print(agent.ask("明天会下雨吗？"))
print("\n--- 对话历史 ---")
print(agent.show_history())
```

**任务2：** 扩展Agent，让它能记住更多信息
```python
# 创建一个有"长期记忆"的Agent类
class MemoryAgent:
    def __init__(self):
        self.short_term_memory = []   # 短期记忆：当前对话
        self.long_term_memory = {}    # 长期记忆：用户偏好
    
    def learn(self, key, value):
        """记住新知识"""
        self.long_term_memory[key] = value
        return f"记住了：{key} = {value}"
    
    def recall(self, key):
        """回忆知识"""
        return self.long_term_memory.get(key, "我不记得这件事")
    
    def forget(self, key):
        """忘记知识"""
        if key in self.long_term_memory:
            del self.long_term_memory[key]
            return f"已忘记：{key}"
        return "这件事本来就不记得"
```

### ✅ 验收标准
- [ ] 运行 `python my_agent.py` 输出正确结果
- [ ] 能解释 `self` 在类方法中的作用
- [ ] 能说出"类"和"对象"的区别（用狗的比喻）

### ⚠️ 常见坑

**坑1：忘记写 `self.`**
```python
# ❌ 错误
def set_name(self, name):
    name = name  # 这里的name是局部变量，函数结束后就没了

# ✅ 正确
def set_name(self, name):
    self.name = name  # self.name 是对象的属性，永久保存
```

**坑2：类方法和实例方法混淆**
```python
class Agent:
    def think(self):        # 实例方法：需要先创建对象
        pass
    
    @staticmethod
    def help():             # 静态方法：不需要对象就能调用
        pass
```

### ⏱️ 预计时间
- 概念理解：30分钟
- 代码练习：60分钟
- 调试和扩展：30分钟
- **总计：约2小时**

### 🚀 拓展挑战
创建一个"学生Agent"，能记录多门课程的成绩，并计算平均分。

---

## Day 2：HTTP与API调用 — Agent如何与外界对话

### 🎯 今日目标
理解HTTP协议的工作原理（请求-响应模型），学会用Python的`requests`库调用第三方API

### 📖 核心概念

**HTTP是什么？**
就像点外卖：
- 你（客户端）发起请求（点餐）
- 餐厅（服务器）处理请求（做菜）
- 餐厅返回响应（送餐）

**一个API调用长什么样？**
```python
import requests

# 调用天气API
response = requests.get(
    "https://api.example.com/weather",
    params={"city": "北京", "apikey": "你的密钥"}
)

# 检查响应状态
if response.status_code == 200:      # 200 = 成功
    data = response.json()           # 把响应转成Python字典
    print(data)
else:
    print(f"出错了，状态码：{response.status_code}")
```

**API调用的四种方法（CRUD）：**
| 方法 | 含义 | 例子 |
|------|------|------|
| GET | 读取数据 | 查询天气、搜索内容 |
| POST | 创建数据 | 发消息、创建记录 |
| PUT | 更新数据 | 修改资料 |
| DELETE | 删除数据 | 删除文件 |

### 🔧 代码任务

**任务1：调用一个免费的API（以必应搜索API或类似为例）**

> 先用简单的免费API练习，比如`http://httpbin.org/get`（返回你发送的请求信息）
```python
import requests

# 练习1：用httpbin测试GET请求
response = requests.get("https://httpbin.org/get", params={"name": "小明", "age": 25})
print(f"状态码: {response.status_code}")
print(f"响应内容:\n{response.json()}")

# 练习2：测试POST请求
response = requests.post(
    "https://httpbin.org/post",
    json={"question": "什么是AI Agent?", "context": "来自课程练习"}
)
print(f"\nPOST响应:\n{response.json()}")
```

**任务2：封装一个API调用工具类**
```python
import requests
from typing import Optional

class APIClient:
    """通用的API调用工具"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")  # 去掉末尾的/
        self.api_key = api_key
        self.session = requests.Session()     # 复用连接，更快
    
    def get(self, endpoint: str, params: dict = None):
        """发送GET请求"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        
        response = self.session.get(url, params=params, headers=headers)
        response.raise_for_status()  # 如果不是200就抛出异常
        return response.json()
    
    def post(self, endpoint: str, data: dict = None):
        """发送POST请求"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        
        response = self.session.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()

# 使用示例
client = APIClient("https://api.openai.com/v1")
# 这里的API Key在实际使用时从环境变量读取
```

### ✅ 验收标准
- [ ] 能说出HTTP请求的三个部分：URL、Headers、Body
- [ ] 成功调用httpbin.org的GET和POST接口
- [ ] 运行上面的APIClient代码不报错
- [ ] 能解释`status_code == 200`的意义

### ⚠️ 常见坑

**坑1：API Key暴露在代码里**
```python
# ❌ 绝对不要这样做
api_key = "sk-xxxxxxxxxxxxxx"

# ✅ 正确做法：使用环境变量
import os
api_key = os.environ.get("OPENAI_API_KEY")
# 或者从.env文件读取
```

**坑2：不检查`status_code`就处理响应**
```python
# ❌ 危险
data = response.json()  # 如果服务器返回404，这里会崩溃

# ✅ 安全
if response.status_code == 200:
    data = response.json()
else:
    print(f"请求失败: {response.status_code} {response.text}")
```

**坑3：忘记处理网络错误**
```python
# ❌ 脆弱
data = requests.get(url).json()

# ✅ 健壮
try:
    data = requests.get(url, timeout=10).json()
except requests.exceptions.Timeout:
    print("请求超时，请检查网络")
except requests.exceptions.RequestException as e:
    print(f"请求失败: {e}")
```

### ⏱️ 预计时间
- 概念理解：30分钟
- API调用练习：60分钟
- 封装工具类：30分钟
- **总计：约2小时**

### 🚀 拓展挑战
写一个函数，批量调用API获取多个城市的天气（用免费天气API）。

---

## Day 3：JSON与数据处理 — Agent的"读心术"

### 🎯 今日目标
掌握JSON数据格式，能在Python字典、JSON字符串、JSON文件之间自由转换，理解AI API的输入输出格式

### 📖 核心概念

**JSON是什么？**
JSON（JavaScript Object Notation）是AI API的"普通话"。几乎所有AI API的输入输出都是JSON格式。

```python
import json

# Python字典 → JSON字符串
data = {"name": "小明", "age": 25, "skills": ["Python", "JavaScript"]}
json_string = json.dumps(data, ensure_ascii=False, indent=2)
print(json_string)
# 输出：
# {
#   "name": "小明",
#   "age": 25,
#   "skills": ["Python", "JavaScript"]
# }

# JSON字符串 → Python字典
parsed = json.loads(json_string)
print(parsed["name"])  # 输出：小明
```

**AI API的消息格式（OpenAI ChatML）：**
```python
messages = [
    {"role": "system", "content": "你是一个有帮助的AI助手"},      # 系统提示
    {"role": "user", "content": "什么是向量数据库？"},             # 用户问题
    {"role": "assistant", "content": "向量数据库是一种..."},      # AI回复
    {"role": "user", "content": "能举个例子吗？"},                 # 用户追问
]
```

### 🔧 代码任务

**任务1：构建AI API的请求体**
```python
import json
import os

# 模拟构建一个发送给AI API的请求
def build_chat_request(user_message, conversation_history=None):
    """
    构建AI对话API的请求体
    """
    # 系统提示：定义Agent的性格
    system_prompt = """你是一个友好、简洁的AI助手。
    如果不知道答案，就说"这个问题我也不太确定"。
    不要编造信息。"""
    
    # 构建消息列表
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    # 添加对话历史（如果有）
    if conversation_history:
        messages.extend(conversation_history)
    
    # 添加当前用户消息
    messages.append({"role": "user", "content": user_message})
    
    # 构建完整请求体
    request_body = {
        "model": "gpt-4o-mini",           # 模型名称
        "messages": messages,             # 对话历史
        "temperature": 0.7,               # 创造性：0-2，越高越随机
        "max_tokens": 1000,                # 最大回复长度
        "stream": False                    # 是否流式输出
    }
    
    return request_body

# 测试
request = build_chat_request(
    "什么是LangChain？",
    conversation_history=[
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好！有什么我可以帮你的吗？"}
    ]
)

print("=== 请求体 ===")
print(json.dumps(request, ensure_ascii=False, indent=2))
```

**任务2：解析AI API的响应**
```python
def parse_chat_response(response_data):
    """
    解析AI API的响应
    """
    try:
        # 提取AI的回复
        ai_message = response_data["choices"][0]["message"]["content"]
        
        # 提取用法统计
        usage = response_data.get("usage", {})
        
        return {
            "reply": ai_message,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0)
        }
    except KeyError as e:
        return {"error": f"响应格式错误，缺少字段：{e}"}

# 模拟一个API响应
mock_response = {
    "id": "chatcmpl-123",
    "object": "chat.completion",
    "created": 1677858242,
    "model": "gpt-4o-mini",
    "choices": [{
        "index": 0,
        "message": {
            "role": "assistant",
            "content": "向量数据库是一种专门用于存储和检索向量数据的数据库..."
        },
        "finish_reason": "stop"
    }],
    "usage": {
        "prompt_tokens": 25,
        "completion_tokens": 150,
        "total_tokens": 175
    }
}

result = parse_chat_response(mock_response)
print(f"AI回复: {result['reply'][:50]}...")
print(f"Token使用: {result['total_tokens']}")
```

**任务3：保存和加载对话历史**
```python
import json
from datetime import datetime

def save_conversation(messages, filename="conversation.json"):
    """保存对话历史到文件"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump({
            "saved_at": datetime.now().isoformat(),
            "messages": messages
        }, f, ensure_ascii=False, indent=2)
    print(f"对话已保存到 {filename}")

def load_conversation(filename="conversation.json"):
    """从文件加载对话历史"""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
            print(f"加载了 {len(data['messages'])} 条消息")
            return data["messages"]
    except FileNotFoundError:
        print("没有找到对话记录，从头开始")
        return []

# 使用
messages = [
    {"role": "user", "content": "你好"},
    {"role": "assistant", "content": "你好！"}
]
save_conversation(messages)
loaded = load_conversation()
```

### ✅ 验收标准
- [ ] 能手写一个符合OpenAI格式的messages数组
- [ ] 成功在字典和JSON字符串之间转换
- [ ] 能从API响应JSON中提取AI的回复
- [ ] 能保存和加载对话历史到文件

### ⚠️ 常见坑

**坑1：`json.dumps()` 不加 `ensure_ascii=False` 导致中文变乱码**
```python
# ❌ 中文会变成\u5f0f\u4e00
json.dumps({"name": "小明"})

# ✅ 正确
json.dumps({"name": "小明"}, ensure_ascii=False)
```

**坑2：把字符串当成字典直接访问**
```python
# ❌ 错误
data = '{"name": "小明"}'
print(data["name"])  # TypeError: string indices must be integers

# ✅ 先转换
data = json.loads('{"name": "小明"}')
print(data["name"])  # 小明
```

**坑3：API响应嵌套太深，不做防御性编程**
```python
# ❌ 一旦结构不对就崩溃
content = response["choices"][0]["message"]["content"]

# ✅ 安全访问
content = (response.get("choices", [{}])[0]
           .get("message", {})
           .get("content", ""))
```

### ⏱️ 预计时间
- JSON概念：20分钟
- 消息格式练习：40分钟
- 数据解析任务：40分钟
- **总计：约1.5小时**

### 🚀 拓展挑战
写一个函数，输入是一个长对话（50+条消息），输出是压缩版本（只保留每5轮的关键信息），避免超过API的context窗口限制。

---

## Day 4：构建Q&A Bot — 让AI回答问题

### 🎯 今日目标
整合前三天的知识，构建一个能调用真实AI API的Q&A Bot，并让它能保存对话历史

### 📖 核心概念

**Q&A Bot的核心逻辑：**
```
用户输入 → 构造消息列表 → 调用AI API → 解析响应 → 显示回答
```

**为什么要保存对话历史？**
因为AI没有记忆！每次请求都是独立的。如果不传历史，AI不知道你们之前聊了什么。

### 🔧 代码任务

**任务：构建完整的Q&A Bot**

```python
# 文件：qa_bot.py
import os
import json
import requests
from datetime import datetime

class QABot:
    """一个能对话的QA机器人"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.conversation_history = []
        
        # 初始系统提示
        self.system_prompt = """你是一个专业、耐心的AI助手。
        回答要简洁明了，尽量用通俗易懂的语言。
        如果涉及代码，用代码块包裹。"""
    
    def _build_messages(self):
        """构建完整的消息列表"""
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        return messages
    
    def ask(self, question):
        """问一个问题"""
        if not question.strip():
            return "请输入有效的问题"
        
        # 把用户问题加入历史
        self.conversation_history.append({
            "role": "user",
            "content": question
        })
        
        # 调用API
        try:
            response = self._call_api()
            answer = self._parse_response(response)
            
            # 把AI回答也加入历史
            self.conversation_history.append({
                "role": "assistant", 
                "content": answer
            })
            
            return answer
        except Exception as e:
            return f"出错了：{str(e)}"
    
    def _call_api(self):
        """调用OpenAI API"""
        messages = self._build_messages()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4o-mini",
            "messages": messages,
            "temperature": 0.7
        }
        
        response = requests.post(
            self.api_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        response.raise_for_status()
        return response.json()
    
    def _parse_response(self, response):
        """解析API响应"""
        return response["choices"][0]["message"]["content"]
    
    def show_history(self):
        """显示对话历史"""
        print(f"\n{'='*50}")
        print(f"📖 对话历史（共 {len(self.conversation_history)} 条消息）")
        print(f"{'='*50}")
        
        for i, msg in enumerate(self.conversation_history, 1):
            role = "👤 你" if msg["role"] == "user" else "🤖 AI"
            print(f"\n{role}:")
            print(f"  {msg['content'][:100]}{'...' if len(msg['content']) > 100 else ''}")
    
    def save_history(self, filename="qa_history.json"):
        """保存对话历史"""
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        print(f"✅ 历史已保存到 {filename}")
    
    def load_history(self, filename="qa_history.json"):
        """加载对话历史"""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                self.conversation_history = json.load(f)
            print(f"✅ 已加载 {len(self.conversation_history)} 条历史记录")
        except FileNotFoundError:
            print("没有找到历史记录")

# 交互式对话函数
def main():
    print("🤖 QA Bot 启动！输入 'quit' 退出，输入 'history' 查看历史，输入 'save' 保存对话")
    print("-" * 50)
    
    bot = QABot()
    
    while True:
        user_input = input("\n👤 你: ").strip()
        
        if user_input.lower() == "quit":
            print("👋 再见！")
            break
        elif user_input.lower() == "history":
            bot.show_history()
        elif user_input.lower() == "save":
            bot.save_history()
        else:
            response = bot.ask(user_input)
            print(f"\n🤖 AI: {response}")

if __name__ == "__main__":
    main()
```

**运行效果示例：**
```
🤖 QA Bot 启动！输入 'quit' 退出，输入 'history' 查看历史，输入 'save' 保存对话
--------------------------------------------------

👤 你: 你好，介绍一下自己

🤖 AI: 你好！我是QA Bot，一个基于OpenAI API的对话助手。
我可以回答各种问题，从技术问题到日常闲聊都可以。
有什么我可以帮助你的吗？

👤 你: 你能做什么？

🤖 AI: 我主要有以下能力：
1. 回答各种问题
2. 帮你写代码
3. 解释技术概念
...

👤 你: quit
👋 再见！
```

### ✅ 验收标准
- [ ] 设置好API Key（环境变量或直接传入）
- [ ] 能和Bot进行3轮以上对话
- [ ] Bot能记住之前说过什么
- [ ] `save` 和 `history` 命令正常工作

### ⚠️ 常见坑

**坑1：API Key没设置**
```
出错了：401 Client Error: Incorrect API key provided
```
解决：确保 `os.environ.get("OPENAI_API_KEY")` 能获取到值

**坑2：对话历史无限增长，超过API的context限制**
```python
# 限制历史长度，比如只保留最近20条
MAX_HISTORY = 20
if len(self.conversation_history) > MAX_HISTORY:
    self.conversation_history = self.conversation_history[-MAX_HISTORY:]
```

**坑3：API调用超时**
```python
# 添加timeout参数，单位是秒
response = requests.post(url, timeout=30)  # 30秒超时
```

### ⏱️ 预计时间
- 代码整合：30分钟
- 调试API调用：30分钟
- 测试多轮对话：30分钟
- **总计：约1.5小时**

### 🚀 拓展挑战
让Bot支持"切换话题"时自动清空历史（比如用户说"新话题"）。

---

## Day 5：对话界面完善 — 多轮对话初体验

### 🎯 今日目标
给Bot加上Web界面（Flask），让它不仅能在终端运行，还能通过浏览器访问。这是Day 6部署到云端的基础。

### 📖 核心概念

**Flask是什么？**
Flask是一个轻量级的Python Web框架。用它，Python代码就能处理HTTP请求，返回网页或API响应。

**为什么需要Web界面？**
- 终端只能一个人用，Web服务可以被所有人访问
- 部署到云端后，Web界面是用户访问的唯一方式

### 🔧 代码任务

**任务：构建Flask Web版QA Bot**

```python
# 文件：app.py
from flask import Flask, render_template, request, jsonify
from qa_bot import QABot  # 复用昨天的Bot类

app = Flask(__name__)

# 创建Bot实例（全局，只创建一次）
bot = QABot()

@app.route("/")
def index():
    """主页"""
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    """处理聊天请求"""
    data = request.get_json()
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400
    
    response = bot.ask(user_message)
    
    return jsonify({
        "response": response,
        "history_count": len(bot.conversation_history)
    })

@app.route("/api/history", methods=["GET"])
def get_history():
    """获取对话历史"""
    return jsonify({
        "history": bot.conversation_history
    })

@app.route("/api/reset", methods=["POST"])
def reset():
    """重置对话"""
    bot.conversation_history = []
    return jsonify({"message": "对话已重置"})

if __name__ == "__main__":
    # 本地开发用这个
    app.run(debug=True, port=5000)
```

```html
<!-- 文件：templates/index.html -->
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>QA Bot - AI对话助手</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #f5f5f5; 
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        header {
            background: #1a237e;
            color: white;
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        header h1 { font-size: 1.2rem; }
        header button {
            background: #ff6d00;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
        }
        #chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            max-width: 800px;
            margin: 0 auto;
            width: 100%;
        }
        .message {
            margin-bottom: 15px;
            padding: 12px 16px;
            border-radius: 12px;
            max-width: 80%;
            line-height: 1.5;
        }
        .user { 
            background: #e3f2fd; 
            margin-left: auto;
            border-bottom-right-radius: 4px;
        }
        .bot { 
            background: white; 
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            border-bottom-left-radius: 4px;
        }
        .input-area {
            background: white;
            padding: 15px 20px;
            border-top: 1px solid #eee;
            display: flex;
            gap: 10px;
            max-width: 800px;
            margin: 0 auto;
            width: 100%;
        }
        #user-input {
            flex: 1;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 8px;
            font-size: 1rem;
        }
        #send-btn {
            background: #1a237e;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
        }
        #send-btn:hover { background: #0d1642; }
        .loading { color: #888; font-style: italic; }
    </style>
</head>
<body>
    <header>
        <h1>🤖 QA Bot</h1>
        <button onclick="resetChat()">新对话</button>
    </header>
    
    <div id="chat-container">
        <div class="message bot">
            你好！我是QA Bot。有什么我可以帮你的吗？
        </div>
    </div>
    
    <div class="input-area">
        <input type="text" id="user-input" placeholder="输入你的问题..." 
               onkeypress="if(event.key==='Enter') sendMessage()">
        <button id="send-btn" onclick="sendMessage()">发送</button>
    </div>

    <script>
        const chatContainer = document.getElementById('chat-container');
        
        function addMessage(text, isUser) {
            const div = document.createElement('div');
            div.className = `message ${isUser ? 'user' : 'bot'}`;
            div.textContent = text;
            chatContainer.appendChild(div);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        async function sendMessage() {
            const input = document.getElementById('user-input');
            const message = input.value.trim();
            if (!message) return;
            
            addMessage(message, true);
            input.value = '';
            
            addMessage('思考中...', false);
            const loadingMsg = chatContainer.lastChild;
            
            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message})
                });
                const data = await res.json();
                
                loadingMsg.textContent = data.response;
            } catch (e) {
                loadingMsg.textContent = '出错了: ' + e.message;
            }
        }
        
        function resetChat() {
            fetch('/api/reset', {method: 'POST'})
                .then(() => {
                    chatContainer.innerHTML = '<div class="message bot">对话已重置！</div>';
                });
        }
    </script>
</body>
</html>
```

### ✅ 验收标准
- [ ] `python app.py` 能启动Flask服务
- [ ] 浏览器访问 `http://localhost:5000` 能看到聊天界面
- [ ] 能发送消息并收到AI回复
- [ ] "新对话"按钮能清空历史

### ⚠️ 常见坑

**坑1：模板文件夹没找到**
```
jinja2.exceptions.TemplateNotFound: index.html
```
解决：确保 `templates/index.html` 文件存在，且在app.py同目录下

**坑2：API请求跨域问题**
Flask开发服务器默认处理同源请求。前端直接用`fetch('/api/chat')`即可。

**坑3：bot是全局变量，多线程不安全**
```python
# 如果需要线程安全，用以下方式：
from flask import Flask
from flask threading import Lock

app = Flask(__name__)
bot = QABot()
bot_lock = Lock()

# 在需要修改bot的地方用锁保护
with bot_lock:
    response = bot.ask(message)
```

### ⏱️ 预计时间
- Flask基础理解：20分钟
- 编写app.py：30分钟
- 编写HTML/CSS/JS：40分钟
- 测试和调试：30分钟
- **总计：约2小时**

### 🚀 拓展挑战
添加一个"消息加载"动画，让用户知道Bot在思考。

---

## Day 6：第一次部署 — 把Bot跑在云上

### 🎯 今日目标
把昨天的Flask Bot部署到Railway或Render，获得一个公开可访问的URL。这是很多学员的"第一次云端部署"，里程碑时刻！

### 📖 核心概念

**Railway/Render是什么？**
两个提供免费Python应用托管的平台。你push代码，它们帮你运行，生成一个 `xxx.railway.app` 或 `xxx.onrender.com` 的URL。

**部署流程：**
```
1. 代码push到GitHub
      ↓
2. Railway/Render 关联GitHub仓库
      ↓
3. 自动检测是Python/Flask项目
      ↓
4. 自动安装依赖（requirements.txt）
      ↓
5. 自动运行 gunicorn app:app
      ↓
6. 生成公开URL ✅
```

**为什么用gunicorn而不是直接`python app.py`？**
- `python app.py` 是开发模式，单线程，生产环境性能差
- `gunicorn` 是生产级WSGI服务器，支持多进程，更稳定

### 🔧 代码任务

**任务1：准备部署文件**

```python
# 文件：requirements.txt
flask==3.0.0
requests==2.31.0
gunicorn==21.2.0
python-dotenv==1.0.0
```

```python
# 文件：.env.example （不是.env！只是模板）
# 复制这份文件，重命名为.env，然后填入你的API Key
OPENAI_API_KEY=sk-your-key-here
```

```python
# 文件：Procfile （Railway/Render需要这个文件知道怎么启动）
web: gunicorn app:app --host 0.0.0.0 --port $PORT
```

```python
# 文件：app.py 修改版（适配云端环境）
import os
from flask import Flask, render_template, request, jsonify
from qa_bot import QABot

app = Flask(__name__)

# Railway/Render的环境变量
bot = QABot(api_key=os.environ.get("OPENAI_API_KEY"))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400
    
    try:
        response = bot.ask(user_message)
        return jsonify({
            "response": response,
            "history_count": len(bot.conversation_history)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/reset", methods=["POST"])
def reset():
    bot.conversation_history = []
    return jsonify({"message": "对话已重置"})

@app.route("/health", methods=["GET"])
def health():
    """健康检查——云平台需要这个来确认服务正常"""
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    # 本地开发用这个，生产用gunicorn
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
```

**任务2：GitHub操作**

```bash
# 在项目目录下初始化Git
git init
git add .
git commit -m "Day 6: 准备部署到Railway"

# 创建.gitignore，保护敏感文件
# 文件：.gitignore
__pycache__/
*.pyc
.env              # 重要！不上传API Key
*.egg-info/
.venv/
```

**任务3：Railway部署步骤（图文版见课程文档）**

1. 访问 [railway.app](https://railway.app)，用GitHub登录
2. 点击 "New Project" → "Deploy from GitHub repo"
3. 选择你的仓库
4. Railway会自动检测Python项目，点击 "Configure"
5. 添加环境变量：`OPENAI_API_KEY` = 你的API Key
6. 点击 "Deploy"，等待3-5分钟
7. 获得URL：`https://your-bot.railway.app` ✅

### ✅ 验收标准
- [ ] GitHub仓库创建并push成功
- [ ] Railway/Render部署成功，没有报错
- [ ] 访问公开URL，能看到聊天界面
- [ ] 发送消息，能收到AI回复

### ⚠️ 常见坑

**坑1：忘记加`.env`到`.gitignore`，API Key泄露**
```
git rm --cached .env
git commit -m "remove .env from tracking"
```
然后立刻在GitHub上轮换你的API Key！

**坑2：端口配置不对**
Railway通过环境变量`PORT`指定端口，代码必须读取这个值：
```python
port = int(os.environ.get("PORT", 5000))
app.run(host="0.0.0.0", port=port)
```

**坑3：依赖安装失败**
确保`requirements.txt`里的包名和版本都是正确的、可安装的。
特别是Flask 3.0+有时候会有兼容性问题。

**坑4：Bot没有记忆（跨请求状态丢失）**
Railway的免费版会在闲置后停止容器，每次重新启动时`bot`对象会重新创建，对话历史就没了。
这是正常的，先接受它——Week 3会用数据库解决这个问题。

### ⏱️ 预计时间
- 准备部署文件：20分钟
- GitHub操作：15分钟
- Railway部署：30分钟（可能需要等）
- 测试和调试：30分钟
- **总计：约1.5-2小时**

### 🚀 拓展挑战
部署成功后，在Discord/微信群分享你的URL，让朋友们测试！

---

## Day 7：部署深化 — 调试、监控、域名绑定

### 🎯 今日目标
学会读日志、排查部署问题、绑定自定义域名，让你的Bot看起来更专业

### 📖 核心概念

**日志是最好的调试工具**
```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.route("/api/chat", methods=["POST"])
def chat():
    logger.info(f"收到请求: {request.get_json()}")
    try:
        response = bot.ask(message)
        logger.info(f"回复成功，长度: {len(response)}")
        return jsonify({"response": response})
    except Exception as e:
        logger.error(f"出错: {str(e)}", exc_info=True)  # exc_info=True打印完整堆栈
        return jsonify({"error": str(e)}), 500
```

**Railway日志查看：**
- Railway Dashboard → 你的项目 → Deployments → 点击具体部署 → Logs

### 🔧 代码任务

**任务1：增强版app.py，带完整日志**

```python
# 文件：app.py
import os
import logging
from flask import Flask, render_template, request, jsonify
from qa_bot import QABot

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 获取API Key
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    logger.warning("OPENAI_API_KEY未设置，部分功能可能不可用")

bot = QABot(api_key=api_key)

@app.route("/")
def index():
    logger.info("访问首页")
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400
    
    logger.info(f"[Chat] 用户消息: {user_message[:50]}...")
    
    try:
        response = bot.ask(user_message)
        logger.info(f"[Chat] AI回复: {response[:50]}... (历史长度: {len(bot.conversation_history)})")
        return jsonify({
            "response": response,
            "history_count": len(bot.conversation_history)
        })
    except Exception as e:
        logger.error(f"[Chat] 错误: {str(e)}", exc_info=True)
        return jsonify({"error": "服务出错，请稍后重试"}), 500

@app.route("/api/reset", methods=["POST"])
def reset():
    count = len(bot.conversation_history)
    bot.conversation_history = []
    logger.info(f"[Reset] 清空了 {count} 条历史")
    return jsonify({"message": f"对话已重置（清除了{count}条记录）"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "bot_ready": bot is not None,
        "has_api_key": bool(api_key)
    })

@app.route("/stats", methods=["GET"])
def stats():
    """查看Bot统计信息"""
    return jsonify({
        "total_messages": len(bot.conversation_history),
        "history_pairs": len(bot.conversation_history) // 2
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"启动服务，端口: {port}")
    app.run(host="0.0.0.0", port=port)
```

**任务2：绑定自定义域名（可选）**

如果你有域名，可以绑定到Railway：

1. Railway Dashboard → 你的项目 → Settings → Domains
2. 输入你的域名（如 `bot.yourdomain.com`）
3. 在你的域名DNS设置中添加CNAME记录：
   ```
   bot.yourdomain.com → CNAME → your-project.railway.app
   ```
4. 等待DNS生效（通常5分钟到24小时）
5. Railway会自动颁发SSL证书

### ✅ 验收标准
- [ ] 查看Railway logs，能看到请求日志
- [ ] `/health` 端点返回 `{"status": "healthy"}`
- [ ] 故意触发一个错误，检查日志是否有堆栈信息
- [ ] （可选）绑定自定义域名成功

### ⚠️ 常见坑

**坑1：日志太多，看不到关键信息**
```python
# 本地调试用DEBUG级别，生产用INFO
log_level = logging.DEBUG if app.debug else logging.INFO
logging.basicConfig(level=log_level)
```

**坑2：生产环境Debug模式没关**
```python
# 危险！允许用户执行任意Python代码
app.run(debug=True)  

# 安全
app.run(debug=False)
```

**坑3：DNS改了但不生效**
- 用 `dig your-domain.com` 检查DNS传播
- 或用 [dnschecker.org](https://dnschecker.org) 查看全球DNS状态
- DNS变更最长需要48小时生效

### ⏱️ 预计时间
- 日志系统：20分钟
- 调试练习：20分钟
- 域名绑定（可选）：20分钟
- **总计：约1小时**

---

## Week 1 总结

**🏅 Week 1 成就徽章：**
- ✅ "API探索者" — 成功调用外部API
- ✅ "第一个线上Agent" — 完成云端部署

**Week 1 技术要点回顾：**
```
类与对象 → HTTP/API → JSON处理 → Q&A Bot → Flask Web → 云端部署
   ↓          ↓           ↓           ↓           ↓           ↓
 Agent基础   网络通信    数据格式    核心逻辑    界面+路由    上线发布
```

**Week 2 预告：**
Week 1的Bot只能回答问题，没有工具，不会记忆。Week 2要给它装上：
- 🔧 工具（Tool）：让它能调用计算器、搜索、代码执行
- 🧠 记忆（Memory）：让它记住之前的对话，用向量数据库做语义搜索
- 🌐 浏览器（Browser）：让它能抓取网页内容

---

# Week 2：核心能力

## "给Agent装上工具和记忆"

**本周主题：** Week 1的Bot是个"嘴炮"，只会回答问题。本周结束，它将具备真正的Agent能力——使用工具、执行任务、记住信息。

**本周隐喻：** Week 1的Agent是个只会说话的鹦鹉，Week 2我们要把它训练成有手（工具）有脑子（记忆）的真正助手。

---

## Day 8：Tool Agent理论 — 什么是工具，为什么需要工具

### 🎯 今日目标
理解Tool Agent的设计思想：为什么Agent需要工具，工具的本质是什么

### 📖 核心概念

**普通Bot vs Tool Agent：**

```
普通Bot：                      Tool Agent：
用户: 3的平方根是多少？          用户: 3的平方根是多少？
Bot: 约等于1.732...            Bot: <调用计算器> 
                                计算器: 1.732...
                                Bot: 约等于1.732...
                                
        只能回答知识问题              能真正完成任务
```

**工具的本质：**
工具是一个函数，接受参数，返回结果。Agent根据用户输入决定调用哪个工具。

```python
# 工具就是一个Python函数
def calculate(expression: str) -> str:
    """计算数学表达式"""
    try:
        result = eval(expression)  # 注意：真实代码要防注入！
        return str(result)
    except:
        return "计算失败"

def search_web(query: str) -> str:
    """搜索网页"""
    # 真实实现会调用搜索引擎API
    return f"关于'{query}'的搜索结果..."

# Agent的"工具箱"
tools = {
    "calculate": {
        "fn": calculate,
        "description": "计算数学表达式，输入是数学公式字符串，返回计算结果"
    },
    "search": {
        "fn": search_web,
        "description": "搜索网页，输入是搜索关键词，返回搜索结果摘要"
    }
}
```

**ReAct模式（Reasoning + Acting）：**
Agent思考并行动的循环：
```
1. Thought（思考）：用户问的是什么？我需要做什么？
2. Action（行动）：调用工具X，参数Y
3. Observation（观察）：工具返回了什么？
4. Response（回复）：根据观察结果回答用户
```

### 🔧 代码任务

**任务：实现一个简单的Tool Agent框架**

```python
# 文件：tool_agent.py
from typing import Callable, Dict, List, Any
import json

class Tool:
    """工具定义"""
    def __init__(self, name: str, description: str, fn: Callable):
        self.name = name
        self.description = description
        self.fn = fn
    
    def __call__(self, *args, **kwargs):
        return self.fn(*args, **kwargs)

class ToolAgent:
    """装备了工具的Agent"""
    
    def __init__(self, llm_callable: Callable):
        self.llm_callable = llm_callable  # 用于决定使用哪个工具的LLM
        self.tools: Dict[str, Tool] = {}
        self.conversation_history = []
    
    def register_tool(self, name: str, description: str, fn: Callable):
        """注册一个新工具"""
        self.tools[name] = Tool(name, description, fn)
        print(f"✅ 注册工具: {name}")
    
    def get_available_tools(self) -> List[Dict]:
        """获取所有可用工具的描述"""
        return [
            {
                "name": name,
                "description": tool.description
            }
            for name, tool in self.tools.items()
        ]
    
    def execute_tool(self, tool_name: str, arguments: Dict) -> str:
        """执行工具"""
        if tool_name not in self.tools:
            return f"错误：找不到工具 '{tool_name}'"
        
        try:
            result = self.tools[tool_name](**arguments)
            return result
        except Exception as e:
            return f"工具执行出错：{str(e)}"
    
    def chat(self, user_input: str) -> str:
        """处理用户对话"""
        self.conversation_history.append({"role": "user", "content": user_input})
        
        # 让LLM决定使用哪个工具
        tool_choice = self.llm_callable(user_input, self.get_available_tools())
        
        # 如果LLM决定调用工具
        if tool_choice.get("use_tool"):
            tool_name = tool_choice["tool_name"]
            arguments = tool_choice["arguments"]
            
            # 执行工具
            observation = self.execute_tool(tool_name, arguments)
            
            # 让LLM根据工具结果生成回复
            response = self.llm_callable(
                f"用户问: {user_input}\n工具'{tool_name}'的返回: {observation}",
                []
            )
            return response
        else:
            # 直接回答
            return tool_choice["response"]

# 模拟LLM（真实场景下会调用OpenAI API）
def mock_llm(user_input: str, available_tools: List[Dict]) -> Dict:
    """模拟LLM决策"""
    if "计算" in user_input or "多少" in user_input:
        return {
            "use_tool": True,
            "tool_name": "calculator",
            "arguments": {"expression": user_input}
        }
    return {
        "use_tool": False,
        "response": "你好！我是Tool Agent。我现在有计算器工具可以用。"
    }

# 工具实现
def calculator(expression: str) -> str:
    """简单的计算器工具"""
    try:
        # 安全警告：真实代码不要用eval！
        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算失败: {e}"

# 使用
agent = ToolAgent(mock_llm)
agent.register_tool("calculator", "计算数学表达式", calculator)

print(agent.chat("你好"))
print(agent.chat("计算 2+2"))
print(agent.chat("15 * 7 + 3"))
```

### ✅ 验收标准
- [ ] 能解释"为什么Agent需要工具"
- [ ] 能说出Tool Agent和普通Bot的区别
- [ ] 能注册一个工具并被Agent调用
- [ ] 理解ReAct循环的四个步骤

### ⏱️ 预计时间
- 概念理解：30分钟
- 代码练习：60分钟
- **总计：约1.5小时**

---

## Day 9：Tool Agent实战 — 自己动手写工具

### 🎯 今日目标
掌握Tool Agent的完整实现，包括如何让LLM正确选择工具，以及如何处理工具返回结果

### 📖 核心概念

**OpenAI Function Calling：**
现代LLM（如GPT-4）支持"函数调用"模式，直接输出结构化的工具调用：

```python
# OpenAI的function calling格式
functions = [
    {
        "name": "calculate",
        "description": "计算数学表达式",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "数学表达式，如 '2+2' 或 'sqrt(3)'"
                }
            },
            "required": ["expression"]
        }
    }
]

# API调用时指定functions参数
response = openai.ChatCompletion.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "计算 15*17"}],
    functions=functions,
    function_call="auto"
)

# LLM会返回这样的结构：
# {
#   "function_call": {
#     "name": "calculate", 
#     "arguments": '{"expression": "15*17"}'
#   }
# }
```

### 🔧 代码任务

**任务1：实现带Function Calling的Tool Agent**

```python
# 文件：advanced_tool_agent.py
import os
import json
import requests

class AdvancedToolAgent:
    """使用OpenAI Function Calling的Tool Agent"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.tools = []
        self.conversation_history = []
        
        # 系统提示
        self.system_prompt = """你是一个智能助手，可以调用各种工具来完成任务。
        当用户的问题需要执行某个动作时，选择合适的工具。
        如果不需要工具，直接回答。"""
    
    def register_function(self, name: str, description: str, parameters: dict):
        """注册一个函数工具（OpenAI格式）"""
        self.tools.append({
            "name": name,
            "description": description,
            "parameters": parameters
        })
    
    def call_llm(self, messages):
        """调用OpenAI API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4o-mini",
            "messages": messages,
            "tools": [{"type": "function", "function": t} for t in self.tools],
            "tool_call": "auto"
        }
        
        response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def chat(self, user_message):
        """处理对话"""
        # 添加用户消息
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history + [
            {"role": "user", "content": user_message}
        ]
        
        # 调用LLM
        result = self.call_llm(messages)
        
        # 检查是否有函数调用
        assistant_message = result["choices"][0]["message"]
        
        if assistant_message.get("tool_calls"):
            # 有函数调用
            tool_call = assistant_message["tool_calls"][0]
            function_name = tool_call["function"]["name"]
            arguments = json.loads(tool_call["function"]["arguments"])
            
            # 执行函数
            function_result = self.execute_function(function_name, arguments)
            
            # 添加函数结果到对话
            messages.append(assistant_message)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": str(function_result)
            })
            
            # 再次调用LLM，生成最终回复
            final_result = self.call_llm(messages)
            final_message = final_result["choices"][0]["message"]["content"]
            
            # 保存到历史
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": final_message})
            
            return final_message
        else:
            # 直接回答
            response = assistant_message["content"]
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": response})
            return response
    
    def execute_function(self, name, arguments):
        """执行注册的函数"""
        # 这里根据函数名找到对应的Python函数并执行
        # 简化版本，实际可以用字典映射
        if name == "calculate":
            return self.calculate(arguments["expression"])
        elif name == "get_weather":
            return self.get_weather(arguments["city"])
        elif name == "search":
            return self.search(arguments["query"])
        else:
            return f"未知函数: {name}"
    
    def calculate(self, expression):
        """计算器工具"""
        try:
            result = eval(expression)
            return f"计算结果：{expression} = {result}"
        except Exception as e:
            return f"计算失败：{e}"
    
    def get_weather(self, city):
        """天气查询工具（模拟）"""
        return f"{city}今天晴天，气温22-28度，适宜出行"
    
    def search(self, query):
        """搜索工具（模拟）"""
        return f"关于'{query}'的最相关信息：...（实际会调用搜索API）"

# 设置工具
agent = AdvancedToolAgent()

agent.register_function(
    name="calculate",
    description="计算数学表达式",
    parameters={
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "数学表达式，如 '2+2' 或 '15*17'"}
        },
        "required": ["expression"]
    }
)

agent.register_function(
    name="get_weather",
    description="查询城市天气",
    parameters={
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "城市名称"}
        },
        "required": ["city"]
    }
)

# 测试
print(agent.chat("你好！"))
print(agent.chat("帮我计算 125 * 8 + 37"))
print(agent.chat("北京今天天气怎么样？"))
```

**任务2：添加更多实用工具**

```python
# 代码执行工具
def execute_code(code: str) -> str:
    """执行Python代码"""
    try:
        import traceback
        output = []
        exec_globals = {}
        exec(code, exec_globals)
        for key, value in exec_globals.items():
            if not key.startswith('_'):
                output.append(f"{key} = {value}")
        return "\n".join(output) if output else "代码执行完成，无输出"
    except Exception as e:
        return f"执行错误：{traceback.format_exc()}"

# 时间工具
from datetime import datetime

def get_current_time(format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """获取当前时间"""
    return datetime.now().strftime(format)

# 注册新工具
agent.register_function(
    name="execute_code",
    description="执行Python代码",
    parameters={
        "type": "object",
        "properties": {
            "code": {"type": "string", "description": "Python代码"}
        },
        "required": ["code"]
    }
)

agent.register_function(
    name="get_current_time",
    description="获取当前时间",
    parameters={
        "type": "object",
        "properties": {
            "format": {"type": "string", "description": "时间格式，如 '%Y-%m-%d'"}
        }
    }
)

print(agent.chat("现在几点了？"))
print(agent.chat("执行代码：print('Hello World')\nx = 10\ny = 20\nprint(x + y)"))
```

### ✅ 验收标准
- [ ] 能用OpenAI Function Calling格式注册工具
- [ ] Agent能根据用户问题自动选择合适的工具
- [ ] 工具返回结果能被正确处理并生成最终回复
- [ ] 注册至少3个不同功能的工具

### ⚠️ 常见坑

**坑1：Function Calling的JSON格式不对**
```python
# parameters必须符合JSON Schema格式
# ❌ 错误
"parameters": {"expression": "string"}

# ✅ 正确
"parameters": {
    "type": "object",
    "properties": {
        "expression": {"type": "string", "description": "数学表达式"}
    },
    "required": ["expression"]
}
```

**坑2：工具返回结果太长**
LLM的context有限，工具返回的内容要控制长度：
```python
def search(self, query):
    results = perform_search(query)
    return json.dumps(results[:3])  # 只返回前3条
```

### ⏱️ 预计时间
- Function Calling概念：30分钟
- 框架实现：60分钟
- 工具扩展：30分钟
- **总计：约2小时**

### 🚀 拓展挑战
写一个"网页截图工具"，让Agent能抓取任意URL的页面内容摘要。

---

## Day 10：Memory Agent理论 — Agent的记忆体系

### 🎯 今日目标
理解Agent为什么需要记忆，区分短期记忆（对话历史）和长期记忆（向量数据库），理解"语义搜索"的概念

### 📖 核心概念

**Agent的记忆金字塔：**

```
         ┌─────────────┐
         │   长期记忆   │  ← 向量数据库，存储所有重要信息
         │  (Vector DB) │
         ├─────────────┤
         │   短期记忆   │  ← 当前对话历史
         │(Conversation)│
         ├─────────────┤
         │   工作记忆   │  ← LLM在思考时使用的上下文
         │  (Context)  │
         └─────────────┘
```

**为什么需要向量数据库？**

普通数据库：精确匹配
```
用户: "我的狗叫小白"
普通搜索: "小白" → 精确匹配"小白"
         但搜不到 "我的宠物叫什么"
```

向量数据库：语义相似
```
用户: "我的狗叫什么"
向量搜索: → 找到 "小白"
         因为在语义上这是相关的
```

**向量是什么？**
把文字变成一串数字（向量），相似的内容有相似的向量。

```python
# 语义相似例子
"我的狗叫小白" → [0.12, 0.45, 0.78, ...]
"我的宠物叫什么" → [0.13, 0.44, 0.79, ...]  # 向量很接近！

"今天天气不错" → [0.91, 0.02, 0.15, ...]
"我的狗叫小白" → [0.12, 0.45, 0.78, ...]   # 向量差距大，不相关
```

### 🔧 代码任务

**任务：理解向量和语义搜索**

```python
# 文件：vector_demo.py
# 用简单的词向量演示概念（真实场景用OpenAI embeddings或Sentence-Transformers）

def simple_tokenize(text):
    """简单分词"""
    return text.lower().replace(",", "").replace(".", "").split()

def simple_vectorize(text, vocabulary):
    """把文本变成向量（词袋模型，简化版）"""
    tokens = simple_tokenize(text)
    vector = [1 if token in tokens else 0 for token in vocabulary]
    return vector

def cosine_similarity(v1, v2):
    """计算余弦相似度"""
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm1 = sum(a * a for a in v1) ** 0.5
    norm2 = sum(b * b for b in v2) ** 0.5
    return dot_product / (norm1 * norm2) if norm1 and norm2 else 0

# 简单词汇表
vocabulary = ["我", "的", "狗", "叫", "什么", "今天", "天气", "不错"]

# 模拟向量
texts = [
    "我的狗叫小白",
    "我的宠物叫什么",
    "今天天气不错"
]

vectors = {text: simple_vectorize(text, vocabulary) for text in texts}

# 测试相似度
print("=== 语义相似度演示 ===")
for t1, v1 in vectors.items():
    for t2, v2 in vectors.items():
        if t1 < t2:  # 避免重复
            sim = cosine_similarity(v1, v2)
            print(f"\n'{t1}' vs '{t2}'")
            print(f"相似度: {sim:.2%}")
            if sim > 0.3:
                print("→ 语义相关！")

print("\n" + "="*50)
print("注意：这只是演示。真实使用中，用OpenAI的text-embedding-3-small")
print("或Sentence-Transformers来生成高质量向量。")
```

### ✅ 验收标准
- [ ] 能解释为什么Agent需要记忆
- [ ] 能区分短期记忆和长期记忆
- [ ] 能说出向量数据库和普通数据库的区别
- [ ] 理解"语义搜索"的意思

### ⏱️ 预计时间
- 概念理解：40分钟
- 演示代码：30分钟
- **总计：约1.5小时**

### 🚀 拓展挑战
用OpenAI的embeddings API（或免费的Sentence-Transformers）把几段话变成向量，计算它们的相似度。

---

## Day 11：Memory Agent实战 — 用向量数据库实现RAG

### 🎯 今日目标
用ChromaDB（轻量级向量数据库）实现记忆系统，让Agent能记住之前的对话内容，并在需要时检索

### 📖 核心概念

**ChromaDB是什么？**
一个专为AI设计的轻量级向量数据库，可以存储文本和它们的向量，快速做相似度搜索。

**RAG是什么？**
Retrieval-Augmented Generation（检索增强生成）：
```
用户问题 → 检索相关记忆 → 把记忆加入Prompt → LLM生成回答
```

### 🔧 代码任务

**任务：实现带向量记忆的Agent**

```bash
# 先安装依赖
pip install chromadb openai sentence-transformers
```

```python
# 文件：memory_agent.py
import os
import json
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

class VectorMemory:
    """基于向量数据库的记忆系统"""
    
    def __init__(self, collection_name="agent_memory"):
        # 初始化ChromaDB（本地存储）
        self.client = chromadb.Client(Settings(
            persist_directory="./chroma_db",  # 持久化存储位置
            anonymized_telemetry=False
        ))
        
        # 创建或获取集合
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Agent记忆存储"}
        )
        
        # 加载embedding模型
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        self.counter = 0
    
    def add(self, text: str, metadata: dict = None):
        """添加记忆"""
        self.counter += 1
        
        # 生成向量
        embedding = self.embedding_model.encode(text).tolist()
        
        # 存储
        self.collection.add(
            ids=[str(self.counter)],
            documents=[text],
            embeddings=[embedding],
            metadatas=[metadata or {"type": "memory"}]
        )
        
        print(f"✅ 添加记忆 [{self.counter}]: {text[:50]}...")
        return self.counter
    
    def search(self, query: str, top_k: int = 3) -> list:
        """搜索相关记忆"""
        # 生成查询向量
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # 搜索
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        return [
            {
                "text": doc,
                "metadata": meta,
                "distance": dist
            }
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )
        ]
    
    def get_relevant_memories(self, query: str, threshold: float = 1.5) -> str:
        """获取与查询相关的记忆，拼接成字符串"""
        results = self.search(query)
        
        relevant = [
            r["text"] for r in results 
            if r["distance"] < threshold
        ]
        
        if relevant:
            return "以下是相关的记忆：\n" + "\n".join(f"- {r}" for r in relevant)
        return ""


class MemoryAgent:
    """有记忆的Agent"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.memory = VectorMemory()
        self.conversation_history = []
        
        # 告诉LLM它有记忆系统
        self.system_prompt = """你是一个有记忆的智能助手。
        当用户提到之前说过的内容时，你应该能从记忆中检索相关信息。
        如果有相关记忆，在回答时提及。"""
    
    def chat(self, user_input: str) -> str:
        """处理对话"""
        # 1. 检索相关记忆
        relevant_memories = self.memory.get_relevant_memories(user_input)
        
        # 2. 构建消息
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # 添加相关记忆
        if relevant_memories:
            messages.append({
                "role": "system",
                "content": f"【相关记忆】\n{relevant_memories}"
            })
        
        # 添加对话历史（限制长度）
        messages.extend(self.conversation_history[-10:])
        messages.append({"role": "user", "content": user_input})
        
        # 3. 调用LLM（这里用模拟函数代替真实API）
        response = self._call_llm(messages)
        
        # 4. 存入记忆
        self.memory.add(
            text=user_input,
            metadata={"type": "user_message", "response_preview": response[:50]}
        )
        
        # 5. 保存对话历史
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response
    
    def _call_llm(self, messages):
        """模拟LLM调用"""
        # 真实实现会调用OpenAI API
        return f"【模拟回复】你说了：{messages[-1]['content']}"
    
    def show_memories(self):
        """查看所有记忆"""
        results = self.memory.collection.get()
        print(f"\n📖 共有 {len(results['documents'])} 条记忆：")
        for doc, meta in zip(results["documents"], results["metadatas"]):
            print(f"  - {doc[:60]}...")


# 使用演示
print("=" * 50)
print("🧠 记忆Agent演示")
print("=" * 50)

agent = MemoryAgent()

# 对话1：告诉Agent一些信息
print("\n[对话1]")
print(agent.chat("我叫小明，是一名Python开发者。"))
print(agent.chat("我最喜欢的编程语言是Python，因为它简单易学。"))

# 对话2：Agent应该能记住
print("\n[对话2]")
print(agent.chat("我叫什么名字？我最喜欢的语言是什么？"))
print(agent.chat("我擅长什么？"))

# 查看记忆
print("\n[查看记忆]")
agent.show_memories()
```

### ✅ 验收标准
- [ ] ChromaDB安装成功
- [ ] 能添加记忆到向量数据库
- [ ] 搜索能返回语义相关的结果
- [ ] Agent能利用记忆回答"之前说过什么"类型的问题

### ⚠️ 常见坑

**坑1：ChromaDB版本兼容性问题**
```
ImportError: cannot import name 'Settings' from 'chromadb'
```
解决：新版本ChromaDB API变了，检查当前版本的import方式：
```python
# ChromaDB 0.4+ 的写法
import chromadb
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("name")
```

**坑2：embedding模型下载慢**
第一次运行会下载模型（约90MB），确保网络稳定。
可以用镜像或预先下载。

**坑3：内存不足**
ChromaDB会占用内存。对于很小规模的记忆，几MB就够了。如果遇到内存问题，检查是否有大文件被加载。

### ⏱️ 预计时间
- ChromaDB安装：15分钟（可能更久）
- 概念和代码：60分钟
- 测试记忆功能：30分钟
- **总计：约1.5-2小时**

### 🚀 拓展挑战
给Agent添加"遗忘"功能——让用户能删除特定记忆，或者设置记忆自动过期。

---

## Day 12：Browser Agent — 让Agent上网

### 🎯 今日目标
让Agent能访问网页、抓取内容、理解HTML结构

### 📖 核心概念

**Browser Agent能做什么？**
- 抓取网页内容
- 提取特定信息（标题、链接、价格等）
- 填写表单、点击按钮（Selenium/Playwright）
- 做市场调研、价格比较、新闻聚合

**工具 vs Browser Agent：**
```
Tool Agent:  问 "今天的天气" → API返回 → 回答
Browser Agent: 问 "帮我看看京东上iPhone的价格" 
              → 抓取京东页面 → 解析HTML → 提取价格 → 回答
```

### 🔧 代码任务

**任务1：基础网页抓取**

```bash
pip install requests beautifulsoup4 lxml
```

```python
# 文件：basic_scraper.py
import requests
from bs4 import BeautifulSoup

def fetch_page(url: str) -> str:
    """获取网页内容"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.text

def parse_article(url: str) -> dict:
    """解析新闻文章页面"""
    html = fetch_page(url)
    soup = BeautifulSoup(html, "lxml")
    
    return {
        "title": soup.find("h1").text.strip() if soup.find("h1") else "无标题",
        "content": "\n".join([
            p.text.strip() for p in soup.find_all("p") 
            if p.text.strip() and len(p.text.strip()) > 20
        ][:10]),  # 取前10段
        "links": [
            {"text": a.text.strip(), "href": a.get("href")}
            for a in soup.find_all("a", href=True)[:5]
        ]
    }

def search_articles(keyword: str, site: str = "news.ycombinator.com") -> list:
    """搜索文章（简单演示，实际需要API）"""
    url = f"https://{site}?q={keyword}"
    html = fetch_page(url)
    soup = BeautifulSoup(html, "lxml")
    
    results = []
    for item in soup.select(".athing")[:5]:  # Hacker News格式
        title_elem = item.select_one(".titleline > a")
        if title_elem:
            results.append({
                "title": title_elem.text,
                "url": title_elem.get("href"),
                "score": item.select_one(".score").text if item.select_one(".score") else "0"
            })
    
    return results

# 测试
print("=== 文章解析 ===")
article = parse_article("https://news.ycombinator.com/")
print(f"标题: {article['title']}")

print("\n=== 搜索测试 ===")
results = search_articles("AI")
for r in results:
    print(f"- [{r['score']}] {r['title']}")
```

**任务2：构建Browser Agent工具**

```python
# 文件：browser_agent.py
import requests
from bs4 import BeautifulSoup
from typing import Dict, List

class BrowserTools:
    """浏览器工具集"""
    
    @staticmethod
    def fetch(url: str) -> str:
        """获取网页HTML"""
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; AI-Agent/1.0)"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return response.text
    
    @staticmethod
    def extract_text(html: str, selector: str = None) -> str:
        """提取文本内容"""
        soup = BeautifulSoup(html, "lxml")
        if selector:
            elements = soup.select(selector)
            return "\n".join(e.text.strip() for e in elements if e.text.strip())
        return soup.get_text()
    
    @staticmethod
    def extract_links(html: str, base_url: str = "") -> List[Dict[str, str]]:
        """提取所有链接"""
        soup = BeautifulSoup(html, "lxml")
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            # 处理相对URL
            if href.startswith("/"):
                href = base_url.rstrip("/") + href
            links.append({
                "text": a.text.strip() or "[无文字链接]",
                "href": href
            })
        return links
    
    @staticmethod
    def summarize_page(url: str) -> str:
        """总结页面内容（模拟，实际会调用LLM）"""
        html = BrowserTools.fetch(url)
        soup = BeautifulSoup(html, "lxml")
        
        # 提取关键信息
        title = soup.find("title")
        title_text = title.text.strip() if title else "无标题"
        
        # 提取主要内容段落
        paragraphs = [
            p.text.strip() for p in soup.find_all("p") 
            if len(p.text.strip()) > 50
        ][:5]
        
        return f"""页面摘要：
标题：{title_text}
主要内容：{" ".join(paragraphs[:3])}
链接数量：{len(soup.find_all('a', href=True))}
"""


class BrowserAgent:
    """能浏览网页的Agent"""
    
    def __init__(self):
        self.browser = BrowserTools()
        self.conversation_history = []
    
    def browse(self, url: str) -> str:
        """浏览网页并总结"""
        try:
            summary = self.browser.summarize_page(url)
            return summary
        except Exception as e:
            return f"浏览失败：{str(e)}"
    
    def search_and_browse(self, keyword: str) -> str:
        """搜索并浏览第一个结果"""
        # 实际实现会调用搜索引擎
        # 这里用Hacker News演示
        search_url = f"https://hn.algolia.com/?q={keyword}"
        
        try:
            html = self.browser.fetch(search_url)
            soup = BeautifulSoup(html, "lxml")
            
            # 提取搜索结果
            results = []
            for item in soup.select(".story-row")[:3]:
                title_elem = item.select_one(".story-title a")
                if title_elem:
                    results.append({
                        "title": title_elem.text.strip(),
                        "url": title_elem.get("href", "")
                    })
            
            if not results:
                return f"没有找到关于'{keyword}'的结果"
            
            # 浏览第一个结果
            first_url = results[0]["url"]
            if not first_url.startswith("http"):
                first_url = "https://news.ycombinator.com/" + first_url
            
            summary = self.browse(first_url)
            return f"搜索'{keyword}'，第一个结果：\n{summary}"
            
        except Exception as e:
            return f"搜索失败：{str(e)}"
    
    def chat(self, user_input: str) -> str:
        """处理用户输入"""
        self.conversation_history.append({"role": "user", "content": user_input})
        
        if user_input.startswith("浏览:"):
            url = user_input[3:].strip()
            response = self.browse(url)
        elif user_input.startswith("搜索:"):
            keyword = user_input[3:].strip()
            response = self.search_and_browse(keyword)
        else:
            response = "提示：输入 '浏览: URL' 查看网页，或 '搜索: 关键词' 搜索"
        
        self.conversation_history.append({"role": "assistant", "content": response})
        return response


# 演示
agent = BrowserAgent()
print(agent.chat("搜索: Python AI"))
```

### ✅ 验收标准
- [ ] 能抓取网页HTML
- [ ] 能用BeautifulSoup解析HTML
- [ ] Agent能访问URL并提取内容
- [ ] 能提取链接列表

### ⏱️ 预计时间
- BeautifulSoup基础：30分钟
- 网页抓取练习：40分钟
- Browser Agent实现：40分钟
- **总计：约1.5-2小时**

---

## Day 13：Browser Agent深化 — 自动化网页操作

### 🎯 今日目标
用Playwright实现更高级的浏览器自动化：点击、填写表单、处理动态加载的页面

### 📖 核心概念

**为什么需要Playwright而不是BeautifulSoup？**
- BeautifulSoup只能解析已加载的HTML
- 很多现代网页用JavaScript动态加载内容
- Playwright可以真正控制浏览器，执行JS，等待动态内容

**Playwright vs Selenium：**
| 特性 | Playwright | Selenium |
|------|-----------|----------|
| 速度 | 快 | 较慢 |
| API设计 | 现代化 | 老旧 |
| 等待机制 | 自动等待 | 手动等待 |
| 截图/PDF | 原生支持 | 需插件 |

### 🔧 代码任务

```bash
pip install playwright
playwright install chromium  # 安装浏览器
```

```python
# 文件：playwright_agent.py
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

class PlaywrightBrowser:
    """基于Playwright的浏览器"""
    
    def __init__(self, headless: bool = True):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.page = self.browser.new_page()
    
    def goto(self, url: str):
        """访问页面"""
        self.page.goto(url, wait_until="networkidle")
        return self
    
    def screenshot(self, path: str = "screenshot.png"):
        """截图"""
        self.page.screenshot(path=path)
        print(f"📸 截图已保存: {path}")
    
    def click(self, selector: str):
        """点击元素"""
        self.page.click(selector)
    
    def fill(self, selector: str, text: str):
        """填写表单"""
        self.page.fill(selector, text)
    
    def get_content(self) -> str:
        """获取页面HTML"""
        return self.page.content()
    
    def get_text(self, selector: str = None) -> str:
        """获取文本"""
        if selector:
            return self.page.text_content(selector) or ""
        return self.page.inner_text("body")
    
    def wait_for_selector(self, selector: str, timeout: int = 5000):
        """等待元素出现"""
        self.page.wait_for_selector(selector, timeout=timeout)
    
    def close(self):
        """关闭浏览器"""
        self.browser.close()
        self.playwright.stop()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


class AutomationAgent:
    """自动化Agent"""
    
    def __init__(self):
        self.conversation_history = []
    
    def screenshot_page(self, url: str, path: str = "page.png") -> str:
        """截取页面"""
        try:
            with PlaywrightBrowser(headless=True) as browser:
                browser.goto(url)
                browser.screenshot(path)
                return f"✅ 截图已保存到 {path}"
        except Exception as e:
            return f"❌ 截图失败：{str(e)}"
    
    def fill_form(self, url: str, form_data: dict, submit_selector: str = None) -> str:
        """填写表单"""
        try:
            with PlaywrightBrowser(headless=True) as browser:
                browser.goto(url)
                
                # 填写表单
                for selector, value in form_data.items():
                    browser.fill(selector, value)
                
                # 点击提交
                if submit_selector:
                    browser.click(submit_selector)
                    browser.wait_for_load_state("networkidle")
                
                # 获取结果
                result = browser.get_text("body")[:500]
                return f"表单已提交，页面内容：\n{result}"
        except Exception as e:
            return f"❌ 表单提交失败：{str(e)}"
    
    def scrape_dynamic_page(self, url: str, item_selector: str) -> list:
        """抓取动态加载的页面"""
        try:
            with PlaywrightBrowser(headless=True) as browser:
                browser.goto(url)
                
                # 等待内容加载
                browser.wait_for_selector(item_selector)
                
                # 获取内容
                items = browser.page.query_selector_all(item_selector)
                
                results = []
                for item in items[:10]:  # 取前10个
                    results.append({
                        "text": item.inner_text()[:100],
                        "href": item.get_attribute("href") or ""
                    })
                
                return results
        except Exception as e:
            return [{"error": str(e)}]
    
    def chat(self, user_input: str) -> str:
        """对话入口"""
        self.conversation_history.append({"role": "user", "content": user_input})
        
        if user_input.startswith("截图:"):
            url = user_input[3:].strip()
            response = self.screenshot_page(url)
        else:
            response = "提示：输入 '截图: URL' 截取页面"
        
        self.conversation_history.append({"role": "assistant", "content": response})
        return response


# 演示
print("=== Playwright Agent 演示 ===")
agent = AutomationAgent()

# 截取一个网页
result = agent.chat("截图: https://example.com")
print(result)

# 如果你有其他需要登录的页面，可以这样：
# result = agent.fill_form(
#     "https://example.com/login",
#     {"#username": "user", "#password": "pass"},
#     "button[type=submit]"
# )
```

### ✅ 验收标准
- [ ] Playwright安装成功
- [ ] 能用Playwright打开网页
- [ ] 能截取页面截图
- [ ] 能等待动态内容加载

### ⚠️ 常见坑

**坑1：Playwright安装浏览器失败**
```bash
# 用国内镜像
playwright install chromium --with-deps
# 或者指定源
PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright playwright install chromium
```

**坑2：等待时间不够**
```python
# ❌ 可能失败
page.click("button")

# ✅ 自动等待，更可靠
page.click("button")
page.wait_for_load_state("networkidle")  # 等待网络空闲
```

**坑3：headless模式下某些网站行为不同**
某些网站会检测headless模式并拒绝访问。加个随机User-Agent有时候有用。

### ⏱️ 预计时间
- Playwright安装：20分钟（可能需要）
- 基础操作：40分钟
- 高级操作：40分钟
- **总计：约1.5-2小时**

---

## Day 14：中场项目 — 组合研究助手

### 🎯 今日目标
把Week 2学到的Tool Agent + Memory Agent + Browser Agent组合起来，构建一个完整的"研究助手"

### 📖 项目概述

**研究助手 = Tool Agent + Memory + Browser**

```
用户: "帮我研究一下RAG技术"
       ↓
1. Browser搜索最新RAG论文/文章
       ↓
2. Browser抓取内容
       ↓
3. Tool提取关键信息（摘要、作者、结论）
       ↓
4. Memory存储研究结果
       ↓
5. 汇总成研究报告
```

### 🔧 代码任务

```python
# 文件：research_assistant.py
import os
from typing import List, Dict
from datetime import datetime

# 导入之前实现的组件
from tool_agent import ToolAgent
from memory_agent import VectorMemory
from browser_agent import BrowserTools

class ResearchAssistant:
    """研究助手：组合Browser + Tool + Memory"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.browser = BrowserTools()
        self.memory = VectorMemory()
        
        # 工具
        self.tools = {
            "browser_search": self._browser_search,
            "extract_key_info": self._extract_key_info,
            "save_to_memory": self._save_to_memory,
            "recall_memories": self._recall_memories,
            "generate_report": self._generate_report,
        }
        
        self.current_study = {}  # 当前研究的状态
    
    def _browser_search(self, query: str) -> str:
        """搜索网页"""
        results = self.browser.search(query)
        if results:
            self.current_study["last_search_results"] = results
            return f"找到 {len(results)} 条结果：\n" + \
                   "\n".join(f"- {r['title']}" for r in results[:5])
        return "没有找到结果"
    
    def _extract_key_info(self, url: str) -> str:
        """提取网页关键信息"""
        html = self.browser.fetch(url)
        summary = self.browser.summarize_page(url)
        self.current_study["last_page_summary"] = summary
        return summary
    
    def _save_to_memory(self, topic: str, content: str) -> str:
        """保存到记忆"""
        self.memory.add(content, {"topic": topic, "type": "research"})
        return f"已保存到记忆：{topic}"
    
    def _recall_memories(self, topic: str) -> str:
        """回忆相关记忆"""
        memories = self.memory.get_relevant_memories(topic)
        if memories:
            return memories
        return "没有找到相关记忆"
    
    def _generate_report(self, topic: str) -> str:
        """生成研究报告"""
        memories = self.memory.search(topic, top_k=10)
        
        report = f"""# 📊 研究报告：{topic}

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}

## 研究摘要
"""
        for i, mem in enumerate(memories, 1):
            report += f"\n### {i}. {mem['metadata'].get('topic', '内容')}\n"
            report += f"{mem['text'][:200]}...\n"
        
        report += """
## 研究结论
（基于以上资料的综合分析）

## 下一步研究方向
"""
        return report
    
    def study(self, topic: str) -> str:
        """开始研究一个主题"""
        self.current_study = {"topic": topic, "steps": []}
        
        steps = []
        
        # Step 1: 搜索
        steps.append("1️⃣ 搜索相关信息...")
        search_results = self._browser_search(topic)
        
        # Step 2: 保存搜索结果到记忆
        steps.append("2️⃣ 保存到记忆...")
        self._save_to_memory(topic, search_results)
        
        # Step 3: 如果有具体URL，提取详情
        if self.current_study.get("last_search_results"):
            first_result = self.current_study["last_search_results"][0]
            if first_result.get("url"):
                steps.append("3️⃣ 抓取详细内容...")
                self._extract_key_info(first_result["url"])
        
        # Step 4: 生成报告
        steps.append("4️⃣ 生成研究报告...")
        report = self._generate_report(topic)
        
        return f"""{'，'.join(steps)}

{report}"""
    
    def chat(self, message: str) -> str:
        """对话入口"""
        if message.startswith("研究:"):
            topic = message[3:].strip()
            return self.study(topic)
        elif message.startswith("回忆:"):
            topic = message[3:].strip()
            return self._recall_memories(topic)
        elif message.startswith("报告:"):
            topic = message[3:].strip()
            return self._generate_report(topic)
        else:
            return f"""研究助手支持以下命令：
- 研究: <主题> — 开始研究某个主题
- 回忆: <关键词> — 搜索相关记忆
- 报告: <主题> — 生成研究报告
"""


# 演示
print("=" * 50)
print("📚 研究助手演示")
print("=" * 50)

assistant = ResearchAssistant()

# 研究一个主题
result = assistant.chat("研究: Python async await")
print(result[:1500])

print("\n" + "=" * 50)
print("📖 查看记忆")
print(assistant.chat("回忆: Python"))
```

### ✅ 验收标准
- [ ] 研究助手能搜索并抓取网页
- [ ] 能把研究内容保存到向量数据库
- [ ] 能根据记忆生成研究报告
- [ ] 能回答"之前研究过什么"的问题

### 🏅 Week 2 成就徽章
- ✅ "工具大师" — 使用了3个以上工具
- ✅ "过目不忘" — 实现向量数据库记忆
- ✅ "浏览器驾驶员" — Agent能访问网页
- ✅ "研究助手" — 完成中场项目

---

# Week 3：独立项目 + 部署上线

## "独立建造、真正上线"

**本周主题：** Week 1-2你跟着教程走，Week 3你自己做决定。从项目选择到生产部署，21天后你有一个真正能拿出手的Agent项目。

**本周隐喻：** 前两周是驾校学习交通规则，Week 3是真正上路开车——你要自己做决策，自己处理突发情况。

---

## Day 15：项目启动 — 选择你的毕业项目

### 🎯 今日目标
从5个候选项目中选择一个，了解项目要求，开始设计和规划

### 📖 项目选择

请从以下5个项目中选择一个作为你的毕业作品：

### 项目A：个人AI助手
**难度：** ⭐⭐⭐
**一句话：** 比Siri更聪明、更可定制的命令行/网页AI助手

**核心功能：**
- 自然语言控制电脑操作
- 保存个人偏好和长期记忆
- 支持多轮对话，理解上下文
- 能执行具体任务（查天气、搜资料、设提醒）

**技术栈：** Python + Flask/Gradio + OpenAI API + SQLite + 向量数据库

**为什么选这个：** 最实用，每天都能用，情感连接最强

---

### 项目B：自动化研究助手
**难度：** ⭐⭐⭐⭐
**一句话：** 输入研究主题，输出结构化报告

**核心功能：**
- 自动搜索相关资料（多搜索引擎）
- 提取关键信息和数据
- 生成结构化报告（摘要、正文、结论、引用）
- 支持导出Markdown/PDF

**技术栈：** Python + Browser Agent + RAG + 报告生成模板

**为什么选这个：** 学术工作者必备，直接提升生产力

---

### 项目C：智能客服Bot
**难度：** ⭐⭐⭐⭐
**一句话：** 支持多轮对话、基于知识库的客服系统

**核心功能：**
- 接入网站/Slack/微信
- 基于知识库回答常见问题
- 多轮对话，支持追问
- 人工转接逻辑
- 访客轨迹跟踪

**技术栈：** Python + Flask + 向量数据库 + 知识库管理 + 多渠道API

**为什么选这个：** 最接近商业场景，能直接展示给雇主/客户

---

### 项目D：代码审查Bot
**难度：** ⭐⭐⭐
**一句话：** 输入GitHub PR，输出代码审查建议

**核心功能：**
- 接入GitHub Webhook
- 读取PR代码和Diff
- 生成审查意见（Bug、性能、安全、可读性）
- 自动评论到PR
- 支持多种编程语言

**技术栈：** Python + GitHub API + 代码解析 + LLM审查

**为什么选这个：** 程序员最爱，GitHub集成有很强的技术展示效果

---

### 项目E：社交媒体管理Agent
**难度：** ⭐⭐⭐⭐
**一句话：** 自动管理社交媒体内容生成和互动

**核心功能：**
- 输入主题/关键词，自动生成帖子
- 排期发布到Twitter/微博等
- 自动回复评论和私信
- 数据统计和效果分析
- 内容合规性检查

**技术栈：** Python + 各平台API + 内容生成 + 定时任务

**为什么选这个：** 营销/运营场景实用，市场需求大

---

### 🔧 今日任务

**任务1：选择项目并创建项目目录**

```bash
# 创建项目目录结构（以项目A为例）
mkdir -p final_project
cd final_project

# 创建子目录
mkdir -p app tools memory static templates tests docs

# 初始化Git
git init
git remote add origin https://github.com/YOUR_USERNAME/final-project.git
```

**任务2：创建项目README**

```markdown
# [项目名称]

## 项目简介
[用2-3句话描述你的项目]

## 核心功能
- [ ] 功能1
- [ ] 功能2
- [ ] 功能3

## 技术栈
- Python 3.10+
- Flask / Gradio
- OpenAI API
- ChromaDB / SQLite

## 快速开始
```bash
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
python app.py
```

## 项目进度
- [x] Day 15: 项目设计和初始化
- [ ] Day 16: 核心功能开发
- [ ] Day 17: 功能整合
- [ ] Day 18: Docker容器化
- [ ] Day 19: 生产部署
- [ ] Day 20-21: 优化和上线

## 演示链接
[部署后会获得URL]
```

**任务3：确定MVP（最小可行产品）**

回答以下问题：
1. 这个项目最核心的功能是什么？（只选一个）
2. 用户怎么用这个产品？
3. 什么功能可以以后再加？

### ✅ 验收标准
- [ ] 选择了毕业项目
- [ ] 创建了项目目录结构
- [ ] 完成了项目README初稿
- [ ] 定义了MVP功能清单

---

## Day 16：项目开发 — 核心功能实现

### 🎯 今日目标
完成MVP（最小可行产品）的核心功能开发

### 📖 开发策略

**MVP优先原则：**
不要想着做出完美的产品。先做一个能跑的最简单版本。

```
MVP思维：
❌ 我要做一个完美的客服Bot
✅ 我先做一个能回答问题的Bot
```

### 🔧 今日任务

根据你选择的项目，实现核心功能：

**项目A（个人助手）：**
```python
# 文件：app/personal_assistant.py
# 核心功能：自然语言命令执行

class PersonalAssistant:
    """个人AI助手核心"""
    
    def __init__(self):
        self.commands = {
            "天气": self.check_weather,
            "提醒": self.set_reminder,
            "搜索": self.search_web,
            "记事": self.take_note,
        }
    
    def parse_command(self, user_input: str) -> tuple:
        """解析用户输入，返回(命令类型, 参数)"""
        for cmd, handler in self.commands.items():
            if cmd in user_input:
                return cmd, user_input
        return "general", user_input
    
    def execute(self, command_type: str, params: dict):
        """执行命令"""
        if command_type in self.commands:
            return self.commands[command_type](params)
        return self.general_query(params)
    
    # ... 实现各个命令处理器
```

**项目B（研究助手）：**
```python
# 文件：app/research_agent.py
# 核心功能：自动搜索+内容提取+报告生成

class ResearchAgent:
    """研究Agent核心"""
    
    def __init__(self):
        self.browser = BrowserTools()
        self.memory = VectorMemory()
    
    def research(self, topic: str) -> str:
        """执行研究流程"""
        # 1. 搜索
        results = self.browser.search(topic)
        # 2. 抓取关键页面
        # 3. 提取信息
        # 4. 生成报告
        return report
```

**其他项目类似结构...**

### ✅ 验收标准
- [ ] MVP核心功能能跑通
- [ ] 没有硬编码的配置都已参数化
- [ ] 有基本的错误处理
- [ ] 代码有注释

---

## Day 17：项目整合 — 工具+记忆+浏览器组合

### 🎯 今日目标
把Day 16的MVP和Week 2的Tool/Memory/Browser组件整合，组成完整的Agent

### 🔧 今日任务

**任务：整合所有组件**

```python
# 文件：app/agent.py
"""
完整的Agent = Tool能力 + Memory能力 + Browser能力
"""

from flask import Flask, request, jsonify, render_template
from your_tools import ToolAgent
from your_memory import VectorMemory  
from your_browser import BrowserTools

class FullAgent:
    """完整Agent"""
    
    def __init__(self):
        self.tools = ToolAgent()     # 工具能力
        self.memory = VectorMemory() # 记忆能力
        self.browser = BrowserTools() # 浏览器能力
    
    def process(self, user_input: str) -> str:
        """处理用户输入"""
        # 1. 先查记忆
        relevant = self.memory.get_relevant_memories(user_input)
        
        # 2. 判断使用什么能力
        intent = self.classify_intent(user_input)
        
        # 3. 执行对应能力
        if intent == "search":
            result = self.browser.search(user_input)
        elif intent == "calculate":
            result = self.tools.calculate(user_input)
        else:
            result = self.tools.chat(user_input)
        
        # 4. 保存到记忆
        self.memory.add(user_input, {"response": result[:100]})
        
        return result

# Flask应用
app = Flask(__name__)
agent = FullAgent()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    response = agent.process(data["message"])
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(port=5000)
```

### ✅ 验收标准
- [ ] 所有组件能协同工作
- [ ] 能处理多种类型的用户请求
- [ ] 有统一的入口和错误处理
- [ ] 前端界面能正常交互

---

## Day 18：Docker容器化 — 打包你的应用

### 🎯 今日目标
用Docker打包你的应用，确保在任何环境都能一致运行

### 📖 核心概念

**为什么用Docker？**
```
开发环境: 在我电脑上能跑
生产环境: 在服务器上能跑

Docker: 在任何地方都能跑 ✅
```

**Docker三剑客：**
- `Dockerfile`：描述如何构建镜像
- `docker build`：根据Dockerfile创建镜像
- `docker run`：运行镜像成容器

### 🔧 代码任务

**任务：创建Dockerfile**

```dockerfile
# 文件：Dockerfile

# 1. 选择基础镜像
FROM python:3.11-slim

# 2. 设置工作目录
WORKDIR /app

# 3. 复制依赖文件
COPY requirements.txt .

# 4. 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 5. 复制应用代码
COPY . .

# 6. 暴露端口
EXPOSE 5000

# 7. 启动命令
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000", "--workers", "2"]
```

**任务：创建docker-compose.yml（本地开发用）**

```yaml
# 文件：docker-compose.yml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./chroma_db:/app/chroma_db  # 持久化向量数据库
    restart: unless-stopped
  
  # 可选：如果你需要Redis
  # redis:
  #   image: redis:7-alpine
  #   ports:
  #     - "6379:6379"
```

**任务：创建requirements.txt**

```text
# 文件：requirements.txt
flask==3.0.0
requests==2.31.0
gunicorn==21.2.0
python-dotenv==1.0.0
chromadb==0.4.22
sentence-transformers==2.3.1
beautifulsoup4==4.12.2
lxml==5.1.0
playwright==1.40.0
```

**任务：本地测试Docker构建**

```bash
# 构建镜像（可能需要10-20分钟）
docker build -t my-agent .

# 本地运行
docker run -p 5000:5000 \
  -e OPENAI_API_KEY=sk-xxx \
  my-agent

# 或者用docker-compose
docker-compose up --build
```

### ✅ 验收标准
- [ ] `docker build` 成功，无报错
- [ ] `docker run` 后应用能正常访问
- [ ] 向量数据库能持久化（重启后数据不丢失）
- [ ] 停止容器不会丢失数据

### ⚠️ 常见坑

**坑1：Python包安装超时**
```dockerfile
# 使用国内镜像
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**坑2：playwright浏览器安装失败**
```dockerfile
# 在Dockerfile中安装playwright浏览器
RUN playwright install chromium --with-deps
```

**坑3：端口冲突**
```bash
# 检查哪个进程占用了端口
lsof -i :5000
# 或者用另一个端口
docker run -p 5001:5000 my-agent
```

### ⏱️ 预计时间
- Docker概念：20分钟
- 编写Dockerfile：30分钟
- 构建和测试：60-90分钟（取决于网络）
- **总计：约2-3小时**

---

## Day 19：生产部署 — Nginx、云服务器、域名

### 🎯 今日目标
在真实云服务器上部署Docker应用，配置Nginx和域名

### 📖 生产部署架构

```
用户请求
    ↓
域名解析 (DNS)
    ↓
Nginx (反向代理 + SSL)
    ↓
Docker容器 (你的应用)
    ↓
ChromaDB (数据持久化)
```

### 🔧 今日任务

**任务1：准备云服务器**

```bash
# 连接服务器（以Ubuntu为例）
ssh root@your-server-ip

# 安装Docker
curl -fsSL https://get.docker.com | sh

# 安装Docker Compose
apt install docker-compose

# 确认安装
docker --version
docker-compose --version
```

**任务2：上传代码到服务器**

```bash
# 在本地
scp -r ./final_project root@your-server-ip:/root/my-agent

# 或者用Git
ssh root@your-server-ip
git clone https://github.com/YOUR_USERNAME/final-project.git
```

**任务3：编写生产环境配置**

```yaml
# 文件：docker-compose.prod.yml
version: '3.8'

services:
  web:
    build: .
    restart: always
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - FLASK_ENV=production
    volumes:
      - ./chroma_db:/app/chroma_db
    networks:
      - web
  
  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro  # SSL证书
    depends_on:
      - web
    networks:
      - web

networks:
  web:
    external: true
```

**任务4：配置Nginx**

```nginx
# 文件：nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream web {
        server web:5000;  # docker-compose服务名
    }
    
    server {
        listen 80;
        server_name your-domain.com;
        
        # 重定向到HTTPS（等会配置SSL）
        # return 301 https://$server_name$request_uri;
        
        location / {
            proxy_pass http://web;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        # 静态文件
        location /static {
            proxy_pass http://web;
        }
    }
}
```

**任务5：启动服务**

```bash
# 在服务器上
cd /root/my-agent

# 创建网络
docker network create web

# 启动（生产环境）
docker-compose -f docker-compose.prod.yml up -d

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f

# 检查状态
docker-compose ps
```

**任务6：配置SSL（Let's Encrypt免费证书）**

```bash
# 安装certbot
apt install certbot python3-certbot-nginx

# 获取证书（先确保域名已解析）
certbot --nginx -d your-domain.com

# 自动续期
certbot renew --dry-run
```

### ✅ 验收标准
- [ ] 服务器上Docker运行正常
- [ ] `curl http://localhost:5000` 能访问应用
- [ ] Nginx反代正常，`http://your-domain.com` 可访问
- [ ] SSL证书生效，`https://` 可用

### ⚠️ 常见坑

**坑1：权限问题**
```bash
# 目录权限
chmod -R 755 /root/my-agent
chown -R 1000:1000 ./chroma_db  # ChromaDB以非root用户运行
```

**坑2：防火墙阻止**
```bash
ufw allow 80
ufw allow 443
ufw allow 22
ufw enable
```

**坑3：域名解析没生效**
```bash
# 检查DNS
dig your-domain.com
# 或
nslookup your-domain.com
```

### ⏱️ 预计时间
- 云服务器准备：20分钟
- 代码上传：10分钟
- Docker配置：30分钟
- Nginx配置：30分钟
- SSL配置：20分钟
- **总计：约2-3小时**

---

## Day 20：性能优化 — 跑得更快、更稳

### 🎯 今日目标
优化应用性能，确保生产环境稳定运行

### 📖 优化清单

**性能优化：**
- [ ] 减少冷启动时间（预热模型）
- [ ] 添加缓存（Redis）
- [ ] 优化数据库查询
- [ ] 减少API调用（批量处理）

**稳定性优化：**
- [ ] 添加健康检查
- [ ] 配置自动重启
- [ ] 日志轮转
- [ ] 监控告警

### 🔧 今日任务

**任务1：健康检查**

```python
# 文件：app/health.py
from flask import jsonify
import chromadb

@app.route("/health")
def health():
    """健康检查"""
    checks = {
        "status": "healthy",
        "api_key_configured": bool(os.environ.get("OPENAI_API_KEY")),
        "chroma_db": "ok"
    }
    
    # 检查ChromaDB
    try:
        client = chromadb.Client()
        client.list_collections()
    except Exception as e:
        checks["chroma_db"] = f"error: {e}"
        checks["status"] = "degraded"
    
    status_code = 200 if checks["status"] == "healthy" else 503
    return jsonify(checks), status_code
```

**任务2：日志配置**

```python
# 文件：app/logging_config.py
import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logging(app):
    """配置日志"""
    if not app.debug:
        # 生产环境日志
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        file_handler = RotatingFileHandler(
            'logs/agent.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Agent startup')
```

**任务3：性能监控**

```python
# 文件：app/metrics.py
import time
from functools import wraps

def timed(func):
    """记录函数执行时间"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"{func.__name__} 耗时: {elapsed:.2f}秒")
        return result
    return wrapper

# 使用示例
@timed
def call_api(messages):
    ...
```

### ✅ 验收标准
- [ ] `/health` 端点返回正确的健康状态
- [ ] 日志文件正常生成
- [ ] 没有明显的性能问题

---

## Day 21：毕业典礼 — 成果分享与下一步

### 🎯 今日目标
整理项目文档，分享成果，规划下一步学习路径

### 📖 毕业清单

**必须完成：**
- [ ] 项目README完整
- [ ] GitHub仓库整理好
- [ ] 线上Demo可访问
- [ ] 项目能演示

**README模板：**

```markdown
# [项目名称]

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 一句话介绍
[用一句话描述你的项目]

## 功能演示
[截图/GIF/在线Demo链接]

## 快速开始
```bash
git clone https://github.com/YOUR_USERNAME/project.git
cd project
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
docker-compose up
```

## 项目架构
[架构图或说明]

## 技术栈
- Backend: Flask, Gunicorn
- Database: ChromaDB, SQLite
- Deployment: Docker, Nginx

## 学到的技能
- Tool Agent开发
- Memory Agent开发（RAG）
- Browser Agent开发
- Docker容器化
- 生产环境部署

## 下一步计划
- [ ] 功能1
- [ ] 功能2

## 致谢
感谢 [21天AI Agent修炼课程](链接)
```

### 🎓 毕业

恭喜你完成了21天修炼！

**你现在拥有的：**
- ✅ 一个真实运行在云端的AI Agent
- ✅ Tool/Memory/Browser三大核心能力
- ✅ Docker容器化经验
- ✅ 生产环境部署经验
- ✅ 一个可写进简历的项目

**继续学习的方向：**
1. **LangChain / LangGraph** — 更高级的Agent框架
2. **Multi-Agent系统** — 多个Agent协作
3. **本地模型** — 用开源模型（如Ollama）减少API依赖
4. **更多工具** — 邮件、日历、数据库等
5. **商业模式** — 把Agent变成SaaS产品

---

## 最终验收标准

**21天全部完成，你将获得：**

```
🎓 AI Agent 开发者 21天修炼 - 毕业证书

学员：[你的名字]
完成日期：[日期]

技能清单：
✅ Python面向对象编程
✅ HTTP API调用
✅ JSON数据处理
✅ AI对话Bot开发
✅ Flask Web开发
✅ 云端部署（Railway/Render）
✅ Tool Agent开发
✅ Memory Agent / RAG
✅ Browser Agent开发
✅ Docker容器化
✅ Nginx反向代理
✅ 生产环境部署

毕业项目：[项目名称]
项目地址：[GitHub链接]
演示地址：[线上URL]

---
"21天后，你不再是被AI浪潮拍打的观望者，
  而是亲手建造Agent的开发者。"
```

---

## 附录：常见问题速查

| 问题 | 解决方案 |
|------|----------|
| API Key过期 | 到OpenAI官网续费/检查用量 |
| 部署失败 | 查看Railway/Render日志 |
| 向量搜索不准 | 调embedding模型或阈值 |
| 容器启动失败 | `docker logs <container>` 查看日志 |
| 域名不生效 | 等待DNS传播或检查CNAME |
| 模型响应慢 | 加缓存或用更快的模型 |

---

*课程版本：v1.0*
*最后更新：2026-03-27*
*祝你修炼成功！🚀*
