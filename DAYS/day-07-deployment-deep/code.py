"""
Day 7: 部署深化 — 日志、监控、域名

🎯 今日任务：掌握生产级部署技能：日志查看、域名绑定、HTTPS配置

THEORY: 为什么需要Day 7？
- Day 6学了部署，但只是"能跑"
- Day 7要学"跑得好"：日志、监控、域名
- 这些是区分新手和老鸟的关键技能

运行方式: python3 code.py
"""

import os
import sys
import time
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from functools import wraps


# ═══════════════════════════════════════════════════════════════════
# 🌐 Flask应用 - 增强版日志和监控
# ═══════════════════════════════════════════════════════════════════

app = Flask(__name__)

# ═══════════════════════════════════════════════════════════════════
# 📝 Flask日志配置
# ═══════════════════════════════════════════════════════════════════

# THEORY: 为什么要配置日志？
# - 线上出问题，唯一能看到的就是日志
# - 没有日志=盲目调试
# - 好的日志=问题秒解

# 创建日志格式器
formatter = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 控制台处理器
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)

# 应用日志
app_logger = logging.getLogger('cloudbot')
app_logger.setLevel(logging.INFO)
app_logger.addHandler(console_handler)

# 请求日志
request_logger = logging.getLogger('cloudbot.requests')
request_logger.setLevel(logging.INFO)
request_logger.addHandler(console_handler)


# ═══════════════════════════════════════════════════════════════════
# 📊 监控指标
# ═══════════════════════════════════════════════════════════════════

class Metrics:
    """简单的应用指标收集器"""
    
    def __init__(self):
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.chat_count = 0
        self.last_request_time = None
        self.last_error_time = None
    
    def record_request(self):
        self.request_count += 1
        self.last_request_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def record_error(self):
        self.error_count += 1
        self.last_error_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def record_chat(self):
        self.chat_count += 1
    
    def get_stats(self):
        uptime = time.time() - self.start_time
        return {
            "uptime_seconds": round(uptime, 2),
            "uptime_human": self._format_uptime(uptime),
            "total_requests": self.request_count,
            "total_chats": self.chat_count,
            "total_errors": self.error_count,
            "error_rate": f"{(self.error_count / max(1, self.request_count) * 100):.2f}%",
            "last_request": self.last_request_time,
            "last_error": self.last_error_time,
            "status": "healthy" if self.error_count == 0 else "degraded"
        }
    
    def _format_uptime(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"


metrics = Metrics()


# ═══════════════════════════════════════════════════════════════════
# 🤖 简单Bot
# ═══════════════════════════════════════════════════════════════════

class SimpleBot:
    """带日志的简单Bot"""
    
    RESPONSES = {
        "greeting": ["你好！😊", "嗨！", "你好呀！ 👋"],
        "who": ["我是Cloud Bot Pro！ 🤖", "我叫Cloud Bot，专业的云端助手！ ☁️"],
        "status": ["运行良好！✨", "一切正常！ 💪"],
        "joke": [
            "为什么程序员总是分不清万圣节和圣诞节？\n因为 Oct 31 = Dec 25 🎃🎄",
            "程序员的两大谎言：\n1. 代码写完我就睡\n2. 这个bug很简单 😂"
        ],
        "default": ["这是个有趣的问题！🤔", "让我想想... 🧐", "好问题！✨"]
    }
    
    def __init__(self):
        self.count = 0
        self.joke_idx = 0
    
    def ask(self, question):
        self.count += 1
        app_logger.info(f"Processing question #{self.count}: {question[:50]}...")
        q = question.lower()
        
        if any(w in q for w in ["你好", "hello", "hi"]):
            return self.RESPONSES["greeting"][self.count % 3]
        elif any(w in q for w in ["你是谁", "who"]):
            return self.RESPONSES["who"][self.count % 2]
        elif any(w in q for w in ["状态", "status"]):
            return self.RESPONSES["status"][self.count % 2]
        elif any(w in q for w in ["笑话", "joke"]):
            r = self.RESPONSES["joke"][self.joke_idx % 2]
            self.joke_idx += 1
            return r
        else:
            return self.RESPONSES["default"][self.count % 3]


bot = SimpleBot()


# ═══════════════════════════════════════════════════════════════════
# 🛡️ 装饰器：请求日志和错误处理
# ═══════════════════════════════════════════════════════════════════

def log_request(f):
    """记录每个请求的装饰器"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        metrics.record_request()
        
        request_logger.info(f"{request.method} {request.path} from {request.remote_addr}")
        
        try:
            result = f(*args, **kwargs)
            elapsed = (time.time() - start_time) * 1000
            request_logger.info(f"{request.path} -> 200 in {elapsed:.2f}ms")
            return result
        except Exception as e:
            metrics.record_error()
            elapsed = (time.time() - start_time) * 1000
            request_logger.error(f"{request.path} -> 500 in {elapsed:.2f}ms: {str(e)}")
            raise
    
    return wrapper


# ═══════════════════════════════════════════════════════════════════
# 📄 HTML内容
# ═══════════════════════════════════════════════════════════════════

HTML_CONTENT = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cloud Bot Pro - Production Ready</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 600px;
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        .header h1 { font-size: 1.3rem; margin-bottom: 5px; }
        .header p { font-size: 0.85rem; opacity: 0.9; }
        .status-bar {
            padding: 10px 20px;
            background: #f5f5ff;
            display: flex;
            justify-content: space-around;
            font-size: 0.75rem;
            color: #666;
            border-bottom: 1px solid #eee;
        }
        .status-item { text-align: center; }
        .status-item .value { font-size: 1rem; font-weight: bold; color: #667eea; }
        .status-item .label { font-size: 0.7rem; color: #999; }
        .chat-area {
            height: 320px;
            overflow-y: auto;
            padding: 20px;
            background: #f5f7fa;
        }
        .message { margin-bottom: 15px; animation: fadeIn 0.3s ease; }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .message.user { text-align: right; }
        .message .bubble {
            display: inline-block;
            padding: 12px 18px;
            border-radius: 18px;
            max-width: 85%;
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
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .typing { display: none; padding: 12px 18px; background: white; border-radius: 18px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 15px; }
        .typing.active { display: flex; align-items: center; gap: 8px; }
        .typing-dots { display: flex; gap: 4px; }
        .typing-dots span { width: 8px; height: 8px; background: #667eea; border-radius: 50%; animation: bounce 1.4s infinite ease-in-out; }
        .typing-dots span:nth-child(1) { animation-delay: -0.32s; }
        .typing-dots span:nth-child(2) { animation-delay: -0.16s; }
        @keyframes bounce { 0%, 80%, 100% { transform: scale(0); } 40% { transform: scale(1); } }
        .input-area { padding: 20px; background: white; border-top: 1px solid #eee; display: flex; gap: 10px; }
        .input-area input { flex: 1; padding: 12px 18px; border: 2px solid #e0e0e0; border-radius: 25px; font-size: 1rem; outline: none; }
        .input-area input:focus { border-color: #667eea; }
        .input-area button { padding: 12px 24px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; border-radius: 25px; font-size: 1rem; cursor: pointer; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Cloud Bot Pro</h1>
            <p>生产级部署 ☁️ | 日志 📊 | HTTPS 🔒</p>
        </div>
        <div class="status-bar">
            <div class="status-item">
                <div class="value" id="uptime">-</div>
                <div class="label">运行时间</div>
            </div>
            <div class="status-item">
                <div class="value" id="requests">0</div>
                <div class="label">请求数</div>
            </div>
            <div class="status-item">
                <div class="value" id="errors">0</div>
                <div class="label">错误数</div>
            </div>
            <div class="status-item">
                <div class="value" id="status">-</div>
                <div class="label">状态</div>
            </div>
        </div>
        <div class="chat-area" id="chatArea">
            <div class="message assistant">
                <div class="bubble">你好！我是Cloud Bot Pro 🤖<br><br>我运行在云端，支持日志监控和HTTPS加密！</div>
            </div>
        </div>
        <div class="typing" id="typing">
            <div class="typing-dots"><span></span><span></span><span></span></div>
            <span style="color:#999;font-size:0.85rem;">处理中...</span>
        </div>
        <div class="input-area">
            <input type="text" id="msgInput" placeholder="输入消息..." onkeypress="if(event.key==='Enter')send()">
            <button onclick="send()">发送</button>
        </div>
    </div>
    <script>
        function updateStats() {
            fetch('/api/stats').then(r=>r.json()).then(d=>{
                document.getElementById('uptime').textContent = d.uptime_human;
                document.getElementById('requests').textContent = d.total_requests;
                document.getElementById('errors').textContent = d.total_errors;
                document.getElementById('status').textContent = d.status === 'healthy' ? '✅' : '⚠️';
            });
        }
        setInterval(updateStats, 5000);
        updateStats();
        
        function send() {
            const input = document.getElementById('msgInput');
            const msg = input.value.trim();
            if (!msg) return;
            add(msg, 'user');
            input.value = '';
            document.getElementById('typing').classList.add('active');
            fetch('/chat', {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body:'message='+encodeURIComponent(msg)})
            .then(r=>r.json())
            .then(d=>{
                document.getElementById('typing').classList.remove('active');
                add(d.response, 'assistant');
                updateStats();
            })
            .catch(()=>{
                document.getElementById('typing').classList.remove('active');
                add('网络错误', 'assistant');
            });
        }
        function add(content, role) {
            const div = document.createElement('div');
            div.className = 'message ' + role;
            div.innerHTML = '<div class="bubble">' + content.replace(/\\n/g,'<br>').replace(/\n/g,'<br>') + '</div>';
            document.getElementById('chatArea').appendChild(div);
            document.getElementById('chatArea').scrollTop = 99999;
        }
    </script>
</body>
</html>'''


# ═══════════════════════════════════════════════════════════════════
# 🛤️ 路由
# ═══════════════════════════════════════════════════════════════════

@app.route("/")
@log_request
def index():
    """首页"""
    return HTML_CONTENT


@app.route("/chat", methods=["POST"])
@log_request
def chat():
    """处理聊天"""
    user_message = request.form.get("message", "").strip()
    
    if not user_message:
        return jsonify({"error": "消息不能为空"})
    
    metrics.record_chat()
    response = bot.ask(user_message)
    
    return jsonify({"response": response})


@app.route("/api/stats")
@log_request
def stats():
    """获取统计信息"""
    return jsonify(metrics.get_stats())


@app.route("/api/health")
@log_request
def health():
    """健康检查接口 - 用于监控服务"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })


@app.route("/api/logs")
@log_request
def logs():
    """日志查看接口（生产环境应该限制访问）"""
    # THEORY: 这个接口在生产环境应该加上认证
    # 否则任何人可以看到你的日志
    app_logger.warning(f"Logs endpoint accessed from {request.remote_addr}")
    return jsonify({
        "message": "日志请在Railway Dashboard查看",
        "docs": "https://docs.railway.app/develop/logs"
    })


# ═══════════════════════════════════════════════════════════════════
# 📚 域名绑定指南
# ═══════════════════════════════════════════════════════════════════

def print_deployment_guide():
    """
    打印域名绑定和监控配置的详细指南
    """
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                   🌐 Day 7 - 生产级部署指南                          ║
╚══════════════════════════════════════════════════════════════════════╝

📊 日志查看（Railway）
───────────────────────────────────────────────────────────────────────
1. 打开 https://railway.app/dashboard
2. 选择你的项目
3. 点击 "Deployments" 标签
4. 选择一个部署
5. 点击 "View Logs"

💡 常用日志级别：
   - INFO:  正常运行信息
   - ERROR: 错误信息（重点关注！）
   - WARNING: 警告信息

🌐 自定义域名绑定
───────────────────────────────────────────────────────────────────────
1. Railway → 项目 → Settings → Domains
2. 添加你的域名（如：chat.yoursite.com）
3. 在你的域名服务商添加DNS记录：

   记录类型: CNAME
   主机记录: chat（或者@表示根域名）
   记录值:   your-project.railway.app

⏱️ DNS传播需要时间（几分钟到48小时）

🔒 HTTPS
───────────────────────────────────────────────────────────────────────
Railway会自动为你的域名申请Let's Encrypt SSL证书！

✅ 验证HTTPS是否生效：
   访问 https://your-domain.com
   看浏览器地址栏是否显示锁标志

📈 监控接口
───────────────────────────────────────────────────────────────────────
本应用提供以下监控接口：

GET /api/stats     - 应用统计（请求数、错误数、运行时间）
GET /api/health    - 健康检查（用于UptimeRobot等监控）

💡 UptimeRobot免费监控：
   - https://uptimerobot.com/
   - 设置每5分钟检测一次 /api/health
   - 服务挂了会邮件通知你

🔧 故障排查
───────────────────────────────────────────────────────────────────────
1. "Connection refused" 错误：
   - 检查应用是否启动成功
   - 检查Railway日志

2. "404 Not Found" 错误：
   - 确认URL拼写正确
   - 确认DNS已生效

3. HTTPS不生效：
   - 等待10-30分钟让证书申请
   - 检查DNS是否正确配置

4. 内存超限（OOMKilled）：
   - Railway免费版有512MB内存限制
   - 优化代码或升级付费版

╔══════════════════════════════════════════════════════════════════════╗
║                       🎓 Week 1 总结                                  ║
╚══════════════════════════════════════════════════════════════════════╝

✅ Day 1: Python面向对象 - 类和对象
✅ Day 2: HTTP与API调用 - requests库
✅ Day 3: JSON数据处理 - json模块
✅ Day 4: OpenAI API - GPT对话
✅ Day 5: Flask Web - Web界面
✅ Day 6: 云端部署 - Railway
✅ Day 7: 生产部署 - 日志、域名、HTTPS

🎉 恭喜完成第一周学习！

📚 下周预告（Week 2: Agent能力强化）
───────────────────────────────────────────────────────────────────────
🔄 多Agent协作
🛠️ Agent工具调用
📚 知识库与向量检索
🔧 Prompt工程进阶
🤖 Agent记忆强化
📱 更多部署方式

继续加油！💪
""")


# ═══════════════════════════════════════════════════════════════════
# 🚀 主程序
# ═══════════════════════════════════════════════════════════════════

def main():
    print("\n" + "="*60)
    print("🌟 Day 7 课程代码：生产级部署")
    print("="*60)
    
    # 打印部署指南
    print_deployment_guide()
    
    # 获取端口
    PORT = int(os.environ.get("PORT", 5000))
    
    print("\n" + "="*60)
    print("🚀 启动生产级Flask服务器...")
    print("="*60)
    print(f"""
📊 监控接口：
   • GET /           - 聊天界面
   • POST /chat      - 发送消息
   • GET /api/stats  - 应用统计
   • GET /api/health - 健康检查

🌐 访问地址：
   本地: http://127.0.0.1:{PORT}
   部署后: https://your-domain.railway.app

💡 按 Ctrl+C 停止服务器
""")
    
    # 记录启动日志
    app_logger.info("="*50)
    app_logger.info("Cloud Bot Pro 启动")
    app_logger.info(f"PORT: {PORT}")
    app_logger.info(f"Python: {sys.version}")
    app_logger.info("="*50)
    
    # 启动应用
    app.run(host="0.0.0.0", port=PORT, debug=False)  # 生产环境不用debug


if __name__ == "__main__":
    main()
