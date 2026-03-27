# Day 5: Flask Web界面 — 给 Agent 装上"脸"

**难度:** ⭐⭐⭐ 中等  
**状态:** ✅ 就绪  
**时间:** ~2小时  
**周:** 第一周：基础铺垫

---

## 🎯 今日目标

学完今天，你能够：

- ✅ 理解 Flask 的核心运行原理（路由、视图、请求/响应）
- ✅ 使用 `@app.route` 定义 URL 路由，掌握 `methods` 参数
- ✅ 用 `render_template` 渲染 HTML 模板
- ✅ 用 `request.get_json()` 获取前端发送的 JSON 数据
- ✅ 用 `jsonify` 返回 JSON 响应，实现前后端分离
- ✅ 理解 CORS 机制，解决跨域问题
- ✅ 用 `session` 管理用户会话状态（对话历史）
- ✅ **亲手跑起来一个带聊天界面的 Web Bot！**

---

## 📖 理论铺垫：你必须懂的 Web 基础知识

### 什么是 Web 服务器？

简单理解：**Web 服务器就是一个永远在线的程序，它监听某个端口（比如 5001），当浏览器请求某个地址时，它返回数据（HTML/JSON/图片等）。**

打个比方：

- 你的 Flask 程序 = 一家餐厅
- 端口（port） = 门牌号（5001）
- URL = 菜单上的菜名（`/api/chat`）
- 路由函数 = 厨师（接收订单，返回菜品）
- 浏览器 = 顾客（发送请求，展示结果）

```
用户打开浏览器 → 输入 http://localhost:5001
      ↓
Flask 收到请求 → "哦，是 GET / 请求！"
      ↓
执行 index() 函数 → 返回 HTML 页面
      ↓
浏览器渲染页面 → 用户看到聊天界面 ✅
```

### 什么是 API？

API（Application Programming Interface）是**程序与程序之间的"对话接口"**。

在 Day 4 我们做的 Bot 是在命令行里对话。今天我们给 Bot 装上一个网页界面——但网页不能直接"调用" Python 函数，它需要通过 **HTTP 请求** 来通信。

这就引出了 **RESTful API** 的概念：

| URL | 方法 | 作用 |
|-----|------|------|
| `/` | GET | 返回聊天页面（HTML） |
| `/api/chat` | POST | 接收用户消息，返回 Bot 回复（JSON） |
| `/api/history` | GET | 获取对话历史（JSON） |
| `/api/reset` | POST | 清空对话历史（JSON） |

> **💡 KEY INSIGHT:** API 不返回 HTML，它返回**结构化数据**（JSON）。前端 JS 拿到 JSON 后，自己决定怎么显示——这就是"前后端分离"的核心思想。

### 什么是 CORS？

CORS = Cross-Origin Resource Sharing（跨域资源共享）。

浏览器有一条安全规则：**网页只能向"同源"的服务器发请求。**

- 你的 Flask 跑在 `http://localhost:5001`
- 你的前端 JS 也从 `http://localhost:5001` 加载 → 同源，✅ OK
- 但如果未来前端和后端分开部署（比如前端在 `http://localhost:3000`，后端在 `http://localhost:5001`）→ 不同源，浏览器会**拦截请求**

解决方式：在 Flask 里安装并启用 `flask-cors`：

```python
from flask_cors import CORS
CORS(app)  # 允许所有来源的跨域请求
```

生产环境建议限定来源：

```python
CORS(app, resources={r"/api/*": {"origins": "https://your-frontend.com"}})
```

---

## 🧠 Flask 核心：最小可用应用

下面这段代码麻雀虽小，五脏俱全。**强烈建议亲手敲一遍**，不要只复制粘贴。

```python
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)                          # 允许跨域请求

# ─── 路由：首页 ───
@app.route('/')
def index():
    return render_template('index.html')

# ─── 路由：聊天 API（POST） ───
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()      # 获取前端发来的 JSON
    message = data.get('message', '')
    return jsonify({'response': f'你说了: {message}'})

# ─── 启动服务器 ───
if __name__ == '__main__':
    app.run(port=5001, debug=True)
```

运行步骤：

```bash
pip install flask flask-cors
python app.py
# 打开浏览器 → http://localhost:5001
```

> **💡 KEY INSIGHT:** `if __name__ == '__main__':` 这行代码确保**只有直接运行这个文件时才启动服务器**，而不是被其他文件 import 时就自动启动。这是 Python 的标准写法，几乎所有 Python Web 项目都用它。

---

## 📖 详细代码解析（`code.py` 逐行讲解）

下面我们对 `code.py` 的核心部分进行逐行解读。代码较长，建议先通读一遍，再回来看解析。

### 1. 导入 & 全局变量

```python
import os
from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
```

- `os`: 用来读取环境变量（如 `SECRET_KEY`）
- `Flask`: 核心类，整个 Web 应用的"心脏"
- `render_template`: 渲染 HTML 模板
- `request`: 请求对象，**每次请求都会自动创建**，包含用户发来的所有数据
- `jsonify`: 把 Python 字典转成 JSON 响应（并设置正确的 `Content-Type: application/json`）
- `session`: 基于 cookie 的会话管理，每个用户有独立的 `session` 字典
- `datetime`: 记录消息时间戳

---

### 2. QABot 类（业务逻辑层）

```python
class SimpleQABot:
    """
    简化版QABot - 用于Flask演示
    """
    
    DEMO_RESPONSES = {
        "greeting": ["你好！😊 有什么想问的吗？", ...],
        "who": ["我是QABot，一个智能问答助手！", ...],
        # ... 更多分类
    }
    
    def __init__(self, name="QABot"):
        self.name = name
        self.message_count = 0
        self.joke_index = 0
    
    def ask(self, question):
        """生成回复"""
        self.message_count += 1
        q = question.lower()
        
        # 关键词匹配 → 返回对应回复
        if any(w in q for w in ["你好", "hello", "hi", "嗨"]):
            return self._choice("greeting")
        # ...
```

> **💡 KEY INSIGHT:** 这里有一个重要的设计原则——**业务逻辑与 Web 框架解耦**。`SimpleQABot` 类完全不依赖 Flask，它只负责"处理消息，返回回复"。这样以后想把 Bot 迁移到 Django、FastAPI、甚至微信机器人上，只需要改 Web 层代码，Bot 本身的逻辑完全不用动。

---

### 3. Flask 应用初始化

```python
app = Flask(__name__)

# Flask配置：密钥（必须！用于签名session cookie，防止篡改）
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

# 创建全局 Bot 实例（整个应用只有一个）
bot = SimpleQABot()
```

**`app.secret_key` 为什么必须设置？**

`session` 的原理是：服务器生成一段数据 → 用 `secret_key` 签名 → 存入用户浏览器的 cookie。下次请求来时，Flask 用同样的 key 验签，确保 cookie 没被篡改。

> **⚠️ 生产环境警告：** 不要用硬编码的 `"dev-secret-key"`！用 `os.environ.get("SECRET_KEY")` 从环境变量读取，或者用 `secrets.token_hex(32)` 生成一个随机值。

---

### 4. 路由一：首页 `GET /`

```python
@app.route("/")
def index():
    """
    首页路由 - 显示聊天界面
    
    THEORY: @app.route装饰器
    - 告诉Flask：这个函数对应 / URL
    - 当用户访问 / 时，执行这个函数
    """
    # render_template 会在 templates/ 文件夹中查找 chat.html
    # 第二个参数 title="QABot 聊天" 是传入模板的变量
    return render_template("chat.html", title="QABot 聊天")
```

> **💡 KEY INSIGHT:** `@app.route("/")` 是**装饰器（Decorator）**。它不是改变函数本身，而是"包裹"函数，给它添加新功能。你可以理解成：
> ```python
> # 这两行是等价的：
> @app.route("/")
> def index(): ...
> 
> # 等价于：
> def index(): ...
> index = app.route("/")(index)
> ```

---

### 5. 路由二：聊天 API `POST /chat`

这是整个应用的核心路由，处理用户发送的每一条消息。

```python
@app.route("/chat", methods=["POST"])
def chat():
    """
    聊天API路由 - 处理用户消息
    
    THEORY: methods=["POST"]
    - 这个路由只接受POST请求
    - 用户发送消息时使用POST
    - GET请求会返回405 Method Not Allowed
    """
    # request.form  获取 POST 表单数据（key="message"，默认空字符串）
    user_message = request.form.get("message", "").strip()
    
    # ── 参数校验 ──
    if not user_message:
        return jsonify({"error": "消息不能为空"})
    
    # ── 初始化会话历史（如果还没有）──
    if "history" not in session:
        session["history"] = []
    
    # ── 保存用户消息到历史 ──
    session["history"].append({
        "role": "user",
        "content": user_message,
        "time": datetime.now().strftime("%H:%M:%S")
    })
    
    # ── 调用 Bot 获取回复 ──
    bot_response = bot.ask(user_message)
    
    # ── 保存 Bot 回复到历史 ──
    session["history"].append({
        "role": "assistant",
        "content": bot_response,
        "time": datetime.now().strftime("%H:%M:%S")
    })
    
    # ── 重要：标记 session 已修改（Flask 需要显式告知）──
    session.modified = True
    
    # ── 返回 JSON 响应 ──
    return jsonify({
        "response": bot_response,
        "history_count": len(session["history"])
    })
```

> **💡 KEY INSIGHT:** 为什么需要 `session.modified = True`？Flask 的 session 默认是**延迟保存**的——只有当它检测到 session 对象被重新赋值时，才会写回。如果只是修改了嵌套对象（如 `session["history"].append()`），Flask 可能检测不到变化。加这一行相当于告诉 Flask："这个 session 被动过了，存一下吧。"

---

### 6. 路由三：清除历史 `POST /clear`

```python
@app.route("/clear", methods=["POST"])
def clear_history():
    """清除对话历史"""
    session["history"] = []
    return jsonify({"message": "历史已清除"})
```

---

### 7. 路由四：获取历史 `GET /history`

```python
@app.route("/history")
def get_history():
    """获取对话历史（用于页面刷新后恢复）"""
    history = session.get("history", [])
    return jsonify({"history": history})
```

注意这里用的是 `.get()` 而不是直接 `session["history"]`，是因为用户可能还没有任何历史，直接访问不存在的 key 会抛出 `KeyError`。

---

### 8. 启动服务器

```python
def main():
    print("🌟 Day 5 课程代码：Flask Web聊天界面")
    # ...
    app.run(host="0.0.0.0", port=5000, debug=True)

if __name__ == "__main__":
    main()
```

参数解释：

| 参数 | 含义 |
|------|------|
| `host="0.0.0.0"` | 监听所有网络接口（允许其他机器访问） |
| `port=5000` | 监听 5000 端口 |
| `debug=True` | 开启调试模式：代码改后自动重载；有错误时显示详细堆栈 |

> **⚠️ 生产环境警告：** `debug=True` 永远不要在生产环境开启！它会导致任意代码执行漏洞。生产环境用 `debug=False` 或设置环境变量 `FLASK_ENV=production`。

---

## 💻 完整代码

运行方式：

```bash
pip install flask flask-cors
python code.py
# 浏览器打开 http://localhost:5000
```

> 完整代码见 `code.py`（约 595 行，包含内嵌 HTML/CSS/JS）。核心逻辑在上面的"详细代码解析"中已逐行讲解，建议对照源码一起看。

---

## 🐛 常见坑：3 个真实踩坑经历 + 解决方案

### 坑一：`POST` 请求收到 405 Method Not Allowed

**错误现象：**

```
Method Not Allowed
The method is not allowed for the requested URL.
```

**原因：** 你定义的路由没有加 `methods=["POST"]`，Flask 默认只接受 `GET`。

```python
# ❌ 默认只有 GET，POST 会 405
@app.route("/api/chat")
def chat():
    ...

# ✅ 显式声明支持 POST
@app.route("/api/chat", methods=["POST"])
def chat():
    ...
```

**解决：**

```python
@app.route("/api/chat", methods=["GET", "POST"])  # 需要什么加什么
def chat():
    ...
```

---

### 坑二：CORS 报错：No 'Access-Control-Allow-Origin' header

**错误现象（浏览器控制台）：**

```
Access to fetch at 'http://localhost:5001/api/chat' from origin 
'http://localhost:3000' has been blocked by CORS policy
```

**原因：**

1. 没有安装 `flask-cors`
2. 或者只装了但没有启用 `CORS(app)`

**解决：**

```bash
pip install flask-cors
```

```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)  # 全局允许所有跨域
```

如果是部分路由需要 CORS：

```python
from flask_cors import cross_origin

@app.route("/api/chat", methods=["POST"])
@cross_origin(origins="http://localhost:3000")
def chat():
    ...
```

---

### 坑三：`session.modified` 导致对话历史不保存

**错误现象：**

刷新页面后，对话历史全丢了，每次都是新的空会话。

**原因：** 用 `session["history"].append(...)` 修改了嵌套对象，但 Flask 没有检测到变化，没有保存。

**解决：** 在修改 session 后显式标记：

```python
session["history"].append({"role": "user", "content": user_message})
session.modified = True   # ← 这一行！不要漏掉
```

**更好的做法（推荐）：** 用一个专门的列表类包装 session：

```python
from flask import session

class SessionDict(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        session.modified = True

# 业务代码中：
session["history"] = SessionDict(session.get("history", []))
session["history"].append({...})  # 自动触发 modified = True
```

---

## ✅ 验收标准：完成今天课程的自检清单

在继续 Day 6 之前，请确保你**能够回答"是"**：

### 基础理解
- [ ] 能用自己的话解释：什么是 Web 服务器？什么是 API？
- [ ] 能解释 `@app.route` 装饰器的作用
- [ ] 能区分 `GET` 请求和 `POST` 请求的使用场景

### 代码能力
- [ ] 能写一个最小 Flask 应用并运行
- [ ] 能定义一个 `POST` 路由，用 `request.get_json()` 读取数据
- [ ] 能用 `jsonify` 返回 JSON 响应
- [ ] 能启用 `CORS`，解决跨域问题
- [ ] 能用 `session` 保存和读取用户数据

### 运行验证
- [ ] 运行 `python code.py`，浏览器能打开 http://localhost:5000
- [ ] 输入任意消息，前端正确显示 Bot 回复
- [ ] 刷新页面，对话历史仍然保留
- [ ] 点击"清除历史"，历史被正确清空

### 进阶挑战（选做）
- [ ] 能把 Bot 换成真实的 OpenAI API（设置了 `OPENAI_API_KEY`）
- [ ] 能用 Chrome DevTools Network 面板看到 `POST /chat` 请求的 JSON 响应
- [ ] 能说出为什么 `app.secret_key` 不能写成硬编码

---

## 🔧 调试指南：如何排查 Flask 应用的问题

### 工具一：`debug=True` + 交互式调试器

```python
if __name__ == '__main__':
    app.run(debug=True)  # 开启交互式调试器
```

当代码出错时，Flask 会显示**可交互的堆栈追踪**：

```
Traceback (most recent call last):
  File "code.py", line 42, in chat
    bot_response = bot.ask(user_message)
AttributeError: 'NoneType' object has no attribute 'ask'
```

点击任意帧可以看到当时所有变量的值。

### 工具二：浏览器 DevTools（最重要的前端调试工具）

1. **Network 面板**：`F12` → Network → 刷新页面 → 找到请求 → 查看 Headers / Payload / Response
2. **Console 面板**：前端 JS 的错误会在这里显示
3. **Elements 面板**：查看 HTML 结构和 CSS 样式

### 工具三：手动打印调试

```python
@app.route("/api/chat", methods=["POST"])
def chat():
    print("=== 收到请求 ===")
    print("data:", request.data)        # 原始请求体
    print("json:", request.get_json())  # JSON 数据
    print("form:", request.form)        # 表单数据
    return jsonify({"ok": True})
```

> **💡 KEY INSIGHT:** 生产环境不要用 `print()` 调试，应该用 Python 的 `logging` 模块：
> ```python
> import logging
> logging.basicConfig(level=logging.DEBUG)
> logger = logging.getLogger(__name__)
> logger.debug("收到数据: %s", request.data)
> ```

### 工具四：`curl` 手动测试 API（不需要浏览器）

```bash
# 测试 GET 路由
curl http://localhost:5000/history

# 测试 POST 路由（模拟前端发请求）
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "message=你好"

# 测试 JSON 格式的 POST
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

---

## 📚 延伸学习 & 练习

### 推荐阅读顺序

1. **Flask 官方文档（Quickstart）**
   https://flask.palletsprojects.com/en/stable/quickstart/
   → 20 分钟通读，覆盖所有基础概念

2. **MDN: HTTP 请求方法**
   https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Methods
   → 搞清楚 GET/POST/PUT/DELETE 的语义

3. **RESTful API 设计规范**
   → 关键词：`REST`、`CRUD`、`资源命名`
   → 推荐阅读： Richardson Maturity Model

### 练习题

**练习 1：添加一个"翻译"功能**

在 `SimpleQABot` 中添加识别"翻译"关键词的逻辑，当用户说"把 XXX 翻译成英文"时，返回一句"翻译功能（Demo）：XXX → English"

**练习 2：支持 JSON 请求体**

`/api/chat` 目前用 `request.form` 获取数据。尝试同时支持 JSON 请求体（`request.get_json()`），让前端可以用 JSON 格式发送数据：

```python
# 前端：
fetch('/api/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: "你好"})
})
```

**练习 3：添加消息时间戳显示**

在聊天界面中，让每条消息显示真实时间（而不只是"刚刚"）。提示：参考 `get_history` API，在每次返回时附带时间信息。

**练习 4：限速保护**

防止用户刷 Bot——在 `chat` 路由中检查：如果用户在 5 秒内发了两条以上的消息，返回错误：

```json
{"error": "发送太频繁了，请稍等一下！"}
```

---

## 🔮 下集预告：Day 6 预告

今天我们做的 Bot 是"**Demo 模式**"——回复是硬编码的。

Day 6 我们将接入**真实的 AI 模型**（OpenAI GPT / 硅基流动等），让 Bot 真正理解用户问题、生成有意义的回复。

预告内容：
- 环境变量管理（`python-dotenv`）
- 调用第三方 AI API
- 流式输出（SSE，Server-Sent Events）
- 错误处理与重试机制

**准备好了吗？去完成验收标准，然后 Day 6 见！ 🚀**
