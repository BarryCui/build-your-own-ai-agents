"""
Day 5: Flask Web界面 — 给Bot装上脸

🎯 今日任务：给QABot添加Web聊天界面

THEORY: 为什么需要Web界面？
- 命令行程序只有程序员会用
- Web界面任何人都能用
- Flask让Python程序变成网站

运行方式: python3 code.py
然后打开浏览器访问 http://127.0.0.1:5000
"""

import os
from flask import Flask, render_template, request, jsonify, session
from datetime import datetime

# THEORY: Flask是Python最流行的Web框架之一
# 轻量级，但功能足够强大
try:
    from flask import Flask
except ImportError:
    print("⚠️ 需要安装Flask: pip install flask")
    print("   演示模式将只展示代码结构，不实际运行")
    import sys
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════
# 🤖 QABot类（简化版，来自Day 4）
# ═══════════════════════════════════════════════════════════════════

class SimpleQABot:
    """
    简化版QABot - 用于Flask演示
    """
    
    DEMO_RESPONSES = {
        "greeting": ["你好！😊 有什么想问的吗？", "嗨！今天想聊些什么？", "你好！我是QABot 🤖"],
        "who": ["我是QABot，一个智能问答助手！", "我叫QABot，专注于回答各种问题 💡"],
        "help": ["我可以回答各种问题！试试问我：\n• Python相关问题\n• 生活常识\n• 百科知识\n• 讲笑话 😊"],
        "joke": [
            "为什么程序员总是分不清万圣节和圣诞节？\n因为 Oct 31 = Dec 25 🎃🎄",
            "程序员的两大谎言：\n1. 代码写完我就睡\n2. 这个bug很简单 😂",
            "一个SQL语句走进酒吧，看到两张表，问：我能JOIN你们吗？ 😅"
        ],
        "python": ["Python是一门简洁优雅的编程语言！📝\n\n```python\nprint('Hello, World!')\n```\n\n你想了解Python的哪方面？"],
        "default": [
            "这是个有趣的问题！🤔 让我想想...",
            "好问题！让我帮你分析一下 📝",
            "让我查一下... 🧐",
            "我明白你的意思了！✨"
        ]
    }
    
    def __init__(self, name="QABot"):
        self.name = name
        self.message_count = 0
        self.joke_index = 0
    
    def ask(self, question):
        """生成回复"""
        self.message_count += 1
        q = question.lower()
        
        if any(w in q for w in ["你好", "hello", "hi", "嗨"]):
            return self._choice("greeting")
        elif any(w in q for w in ["你是谁", "who", "叫什么"]):
            return self._choice("who")
        elif any(w in q for w in ["帮助", "help", "怎么用"]):
            return self._choice("help")
        elif any(w in q for w in ["笑话", "joke", "讲个"]):
            joke = self.DEMO_RESPONSES["joke"][self.joke_index % len(self.DEMO_RESPONSES["joke"])]
            self.joke_index += 1
            return joke
        elif any(w in q for w in ["python", "编程", "代码"]):
            return self._choice("python")
        else:
            return self._choice("default")
    
    def _choice(self, key):
        responses = self.DEMO_RESPONSES[key]
        return responses[self.message_count % len(responses)]


# ═══════════════════════════════════════════════════════════════════
# 🚀 Flask应用
# ═══════════════════════════════════════════════════════════════════

app = Flask(__name__)

# THEORY: Flask配置
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

# THEORY: 创建全局Bot实例
bot = SimpleQABot()


# ═══════════════════════════════════════════════════════════════════
# 📄 路由定义
# ═══════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    """
    首页路由 - 显示聊天界面
    
    THEORY: @app.route装饰器
    - 告诉Flask：这个函数对应 / URL
    - 当用户访问 / 时，执行这个函数
    """
    # THEORY: render_template渲染HTML模板
    # Flask会自动在 templates/ 文件夹中查找
    return render_template("chat.html", title="QABot 聊天")


@app.route("/chat", methods=["POST"])
def chat():
    """
    聊天API路由 - 处理用户消息
    
    THEORY: methods=["POST"]
    - 这个路由只接受POST请求
    - 用户发送消息时使用POST
    - GET请求会返回405 Method Not Allowed
    """
    # THEORY: request.form获取POST表单数据
    user_message = request.form.get("message", "").strip()
    
    if not user_message:
        return jsonify({"error": "消息不能为空"})
    
    # THEORY: session管理会话状态
    # session是一个字典，存储在用户浏览器的cookie中
    if "history" not in session:
        session["history"] = []
    
    # 保存用户消息
    session["history"].append({
        "role": "user",
        "content": user_message,
        "time": datetime.now().strftime("%H:%M:%S")
    })
    
    # 调用Bot获取回复
    bot_response = bot.ask(user_message)
    
    # 保存Bot回复
    session["history"].append({
        "role": "assistant",
        "content": bot_response,
        "time": datetime.now().strftime("%H:%M:%S")
    })
    
    # THEORY: session.modified = True
    # 告诉Flask session被修改了，需要保存
    session.modified = True
    
    # THEORY: jsonify返回JSON响应
    return jsonify({
        "response": bot_response,
        "history_count": len(session["history"])
    })


@app.route("/clear", methods=["POST"])
def clear_history():
    """清除对话历史"""
    session["history"] = []
    return jsonify({"message": "历史已清除"})


@app.route("/history")
def get_history():
    """获取对话历史（用于页面刷新后恢复）"""
    history = session.get("history", [])
    return jsonify({"history": history})


# ═══════════════════════════════════════════════════════════════════
# 📝 HTML模板（内嵌在Python文件中方便演示）
# ═══════════════════════════════════════════════════════════════════

CHAT_HTML = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .chat-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            width: 100%;
            max-width: 500px;
            overflow: hidden;
        }
        
        .chat-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        
        .chat-header h1 {
            font-size: 1.3rem;
            margin-bottom: 5px;
        }
        
        .chat-header p {
            font-size: 0.85rem;
            opacity: 0.9;
        }
        
        .chat-messages {
            height: 400px;
            overflow-y: auto;
            padding: 20px;
            background: #f5f7fa;
        }
        
        .message {
            margin-bottom: 15px;
            animation: fadeIn 0.3s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .message.user {
            text-align: right;
        }
        
        .message .bubble {
            display: inline-block;
            padding: 12px 18px;
            border-radius: 18px;
            max-width: 80%;
            line-height: 1.5;
        }
        
        .message.user .bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .message.assistant .bubble {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            text-align: left;
        }
        
        .message .time {
            font-size: 0.7rem;
            color: #999;
            margin-top: 5px;
        }
        
        .message.user .time {
            text-align: right;
        }
        
        .typing-indicator {
            display: none;
            padding: 12px 18px;
            background: white;
            border-radius: 18px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            margin-bottom: 15px;
        }
        
        .typing-indicator.active {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .typing-dots {
            display: flex;
            gap: 4px;
        }
        
        .typing-dots span {
            width: 8px;
            height: 8px;
            background: #667eea;
            border-radius: 50%;
            animation: bounce 1.4s infinite ease-in-out;
        }
        
        .typing-dots span:nth-child(1) { animation-delay: -0.32s; }
        .typing-dots span:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }
        
        .chat-input {
            padding: 20px;
            background: white;
            border-top: 1px solid #eee;
            display: flex;
            gap: 10px;
        }
        
        .chat-input input {
            flex: 1;
            padding: 12px 18px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 1rem;
            outline: none;
            transition: border-color 0.3s;
        }
        
        .chat-input input:focus {
            border-color: #667eea;
        }
        
        .chat-input button {
            padding: 12px 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 1rem;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .chat-input button:hover {
            transform: translateY(-2px);
        }
        
        .chat-input button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        .chat-footer {
            padding: 10px 20px;
            background: #f5f9ff;
            border-top: 1px solid #eee;
            display: flex;
            justify-content: space-between;
            font-size: 0.8rem;
            color: #666;
        }
        
        .clear-btn {
            background: none;
            border: none;
            color: #f5576c;
            cursor: pointer;
            font-size: 0.8rem;
        }
        
        .clear-btn:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 QABot</h1>
            <p>基于Flask的Web聊天界面</p>
        </div>
        
        <div class="chat-messages" id="chatMessages">
            <div class="message assistant">
                <div class="bubble">
                    你好！我是QABot 🤖<br><br>
                    有什么想问我的吗？
                </div>
                <div class="time">现在</div>
            </div>
        </div>
        
        <div class="typing-indicator" id="typingIndicator">
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            <span style="color: #999; font-size: 0.85rem;">QABot正在思考...</span>
        </div>
        
        <div class="chat-input">
            <input type="text" id="messageInput" placeholder="输入消息..." onkeypress="handleKeyPress(event)">
            <button id="sendBtn" onclick="sendMessage()">发送</button>
        </div>
        
        <div class="chat-footer">
            <span>历史: <span id="historyCount">0</span>条</span>
            <button class="clear-btn" onclick="clearHistory()">清除历史</button>
        </div>
    </div>
    
    <script>
        let messageCount = 0;
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const sendBtn = document.getElementById('sendBtn');
            const message = input.value.trim();
            
            if (!message) return;
            
            messageCount++;
            input.value = '';
            sendBtn.disabled = true;
            
            // 添加用户消息
            addMessage(message, 'user', '刚刚');
            
            // 显示打字指示器
            showTyping();
            
            try {
                // THEORY: fetch API发送POST请求
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: 'message=' + encodeURIComponent(message)
                });
                
                const data = await response.json();
                
                hideTyping();
                
                if (data.error) {
                    addMessage('错误: ' + data.error, 'assistant', '刚刚');
                } else {
                    addMessage(data.response, 'assistant', '刚刚');
                    document.getElementById('historyCount').textContent = data.history_count;
                }
            } catch (error) {
                hideTyping();
                addMessage('网络错误，请重试', 'assistant', '刚刚');
            }
            
            sendBtn.disabled = false;
            input.focus();
        }
        
        function addMessage(content, role, time) {
            const chatMessages = document.getElementById('chatMessages');
            
            // 处理换行
            content = content.replace(/\\n/g, '<br>').replace(/\n/g, '<br>');
            
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + role;
            messageDiv.innerHTML = 
                '<div class="bubble">' + content + '</div>' +
                '<div class="time">' + time + '</div>';
            
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function showTyping() {
            document.getElementById('typingIndicator').style.display = 'flex';
        }
        
        function hideTyping() {
            document.getElementById('typingIndicator').style.display = 'none';
        }
        
        async function clearHistory() {
            try {
                await fetch('/clear', { method: 'POST' });
                document.getElementById('chatMessages').innerHTML = 
                    '<div class="message assistant">' +
                    '<div class="bubble">历史已清除！我们重新开始吧 😊</div>' +
                    '<div class="time">刚刚</div>' +
                    '</div>';
                document.getElementById('historyCount').textContent = '0';
                messageCount = 0;
            } catch (error) {
                alert('清除失败，请重试');
            }
        }
        
        // 页面加载时获取历史
        window.onload = async function() {
            try {
                const response = await fetch('/history');
                const data = await response.json();
                
                if (data.history && data.history.length > 0) {
                    // 清空默认消息
                    document.getElementById('chatMessages').innerHTML = '';
                    
                    // 恢复历史消息
                    data.history.forEach(msg => {
                        addMessage(msg.content, msg.role, msg.time);
                    });
                    
                    document.getElementById('historyCount').textContent = data.history.length;
                    messageCount = data.history.length;
                }
            } catch (error) {
                console.log('无法加载历史记录');
            }
        };
    </script>
</body>
</html>
'''


# THEORY: 注册自定义模板（不依赖外部文件）
# 实际项目中应该把HTML放在 templates/chat.html
from flask import Flask
from io import BytesIO
app.template_folder = None  # 禁用默认模板文件夹

original_render_template = app.render_template
def render_template_wrapper(*args, **kwargs):
    if args and 'chat.html' in str(args[0]):
        return CHAT_HTML
    return original_render_template(*args, **kwargs)

# 由于我们直接返回HTML字符串，需要修改路由
@app.route("/")
def index():
    return CHAT_HTML


# ═══════════════════════════════════════════════════════════════════
# 🚀 启动应用
# ═══════════════════════════════════════════════════════════════════

def main():
    print("\n" + "="*60)
    print("🌟 Day 5 课程代码：Flask Web聊天界面")
    print("="*60)
    print("""
📚 今天的学习内容：
1. Flask Web框架基础
2. @app.route 路由装饰器
3. render_template 渲染HTML模板
4. request 获取用户数据
5. session 管理会话状态
6. jsonify 返回JSON响应

🚀 启动方式：
   python3 code.py
   然后打开浏览器访问 http://127.0.0.1:5000

💡 按 Ctrl+C 停止服务器
""")
    
    # THEORY: app.run() 启动Flask开发服务器
    # debug=True 开启调试模式（代码修改后自动重载）
    app.run(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    main()
