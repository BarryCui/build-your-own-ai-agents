# Day 06：第一次云端部署 — 让你的 Agent 服务全世界

**难度：** ⭐⭐⭐ 中等  
**状态：** ✅ 就绪  
**学习时间：** 约 2.5 小时  
**所属周：** 第一周 · 基础铺垫  
**前置知识：** Day 05（Flask Web 服务）、Day 04（OpenAI API 调用）

---

## 🎯 今日目标

学完今天之后，你将掌握：

1. **理解什么是云端部署**以及为什么需要它
2. **掌握 Railway 平台部署** Flask 应用的完整流程
3. **掌握 Render 平台部署**作为替代方案
4. **正确配置环境变量**，安全地管理敏感信息
5. **排查常见部署错误**，独立解决问题
6. **了解部署之后的下一步**：域名绑定、监控、CI/CD

---

## 🧠 概念铺垫：什么是云端部署？

### 本地开发 vs 云端部署

到目前为止，我们都是在自己的电脑上运行代码：

```
你 → 写代码（VSCode/编辑器）→ 运行（python app.py）→ 打开浏览器 localhost:5001
```

这种方式有几个限制：

| 维度 | 本地运行 | 云端部署 |
|------|---------|---------|
| **访问范围** | 只有你能访问 | 全球任何人都能访问 |
| **运行时间** | 电脑关机就停止 | 24 小时运行（除非你付费关掉）|
| **可扩展性** | 只能自己用 | 可以扩展到支持数千并发 |
| **公网地址** | 无 | 有公开 URL |

### 云服务器是什么？

云服务器本质上是别人的电脑（物理机房里的服务器），你通过互联网远程使用它。

主流云平台：
- **Heroku**（老牌，但免费版已下线）
- **Railway**（新兴，对新手友好，初期有免费额度）
- **Render**（功能强大，免费额度够学习用）
- **Vercel**（擅长前端部署，Serverless）
- **阿里云/腾讯云/AWS**（功能全，但配置复杂）

**我们选择 Railway 和 Render 作为教学平台**，因为它们：
1. 对 GitHub 集成好（代码 push 就自动部署）
2. 有免费额度（够学习和测试）
3. 界面简洁，上手快

---

## 🧠 为什么要部署到云端？

### 场景一：让 AI Agent 服务用户

假设你做了一个 AI 问答助手，你想让：
- 同事使用 → 需要部署
- 客户使用 → 必须部署
- 自己 24 小时可用 → 需要云服务器

### 场景二：Webhook 和 API 服务

很多场景需要你的程序被外部触发：
- GitHub Webhook（代码提交时触发）
- 第三方 API 回调（支付回调、消息推送）
- IoT 设备上报数据

这些都需要一个公网可达的服务。

### 场景三：节省本地资源

本地跑服务会占用你电脑的 CPU/内存/电费。云服务器按需付费，小项目甚至可以免费。

---

## 🧠 部署前准备：项目结构

一个适合部署的 Flask 项目应该有如下结构：

```
my-agent/
├── app.py                 # Flask 应用入口（必须有！）
├── requirements.txt       # Python 依赖列表（关键！）
├── Procfile              # 部署平台启动命令（Railway/Heroku 用）
├── railway.json           # Railway 配置文件（非必需）
├── static/               # 静态文件（CSS/JS/图片）
│   ├── css/
│   └── js/
└── templates/            # HTML 模板
    └── index.html
```

### 关键文件 1：requirements.txt

这个文件列出项目依赖的 Python 包。部署平台会读取它并自动安装依赖。

```
flask>=2.3.0
flask-cors>=4.0.0
openai>=1.0.0
gunicorn>=21.0.0
```

为什么用 `gunicorn` 而不是直接 `python app.py`？
- `python app.py` 是开发服务器，单线程，生产环境性能差
- `gunicorn` 是生产级 WSGI 服务器，多进程，支持并发

### 关键文件 2：Procfile

Procfile 告诉部署平台用什么命令启动你的应用：

```
web: gunicorn app:app -b 0.0.0.0:$PORT -w 4
```

解释：
- `web:` 表示这是一个 Web 应用（Railway 会暴露公网端口）
- `gunicorn app:app` 启动 app.py 中的 app 对象
- `-b 0.0.0.0:$PORT` 绑定到云平台分配的端口（注意：用 `$PORT` 环境变量，不是写死 5001）
- `-w 4` 用 4 个 worker 进程

### 关键文件 3：railway.json（可选）

Railway 的配置文件：

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "numReplicas": 1,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyLimit": 5
  }
}
```

---

## 🧠 Railway 部署详解（详细步骤）

### 第一步：整理代码并推送到 GitHub

**1.1 创建 GitHub 仓库**

1. 登录 [github.com](https://github.com)
2. 点击右上角 `+` → `New repository`
3. 填写仓库名称（推荐：`my-qa-agent`）
4. 选择 `Private`（代码包含 API Key 相关信息，私有更安全）
5. 点击 `Create repository`

**1.2 在本地初始化 Git 并推送**

```bash
cd my-agent

# 初始化 Git
git init

# 添加所有文件
git add .

# 提交（写一个有意义的提交信息）
git commit -m "feat: initial Q&A Agent with Flask + OpenAI"

# 添加远程仓库（替换 YOUR_USERNAME 和 YOUR_REPO）
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

**注意：不要上传包含敏感信息的文件！**

创建一个 `.gitignore` 文件：

```
# 不上传这些文件
.env
.env.local
__pycache__/
*.pyc
.venv/
venv/
*.log
```

### 第二步：在 Railway 上创建项目

**2.1 注册 Railway**

1. 访问 [railway.app](https://railway.app)
2. 点击 `Sign Up`
3. 使用 GitHub 账号登录（最方便）

**2.2 创建新项目**

1. Dashboard 点击 `New Project`
2. 选择 **"Deploy from GitHub repo"**
3. 授权 GitHub（如果还没授权）
4. 选择你的仓库 `my-qa-agent`

Railway 会自动检测这是 Python/Flask 项目并配置好构建流程。

**2.3 等待构建完成**

第一次部署需要：
- 安装 Python 依赖（从 requirements.txt）
- 运行构建命令
- 启动应用

点击项目可以看到构建日志。如果失败，日志里会有明确的错误信息。

### 第三步：配置环境变量

**这是最关键的一步！**

1. 在 Railway 项目页面，点击 **"Variables"** 标签
2. 点击 **"New Variable"**
3. 添加：

| 变量名 | 值 | 说明 |
|--------|-----|------|
| `OPENAI_API_KEY` | `sk-xxxxx-your-actual-key` | 你的 OpenAI API Key |
| `PORT` | `8000` | Railway 会自动设置，但你也可以指定 |

⚠️ **重要**：
- API Key 不要写在代码里！环境变量是最安全的方式
- Railway 会自动隐藏环境变量的值，敏感信息不会泄露

### 第四步：访问你的应用

部署成功后，Railway 会分配一个 URL，格式如：
```
https://my-qa-agent-production.up.railway.app
```

点击即可访问！

**注意**：第一次可能需要等待几秒钟，服务启动需要时间。

### 第五步：自定义域名（可选）

如果想用自定义域名（比如 `agent.yourdomain.com`）：

1. 在 Railway 项目 → **Settings** → **Networking**
2. 点击 **"Generate Domain"** 或 **"Add Custom Domain**
3. 按提示配置 DNS 记录

---

## 🧠 Render 部署详解（替代方案）

Render 是一个功能强大的部署平台，比 Railway 提供更多配置选项。

### 第一步：同样准备 GitHub 仓库

与 Railway 相同的步骤：整理代码 → 推送到 GitHub。

### 第二步：在 Render 创建 Web Service

1. 登录 [render.com](https://render.com)
2. 点击 **"New +"** → **"Web Service"**
3. Connect 你的 GitHub 账号
4. 选择你的仓库

### 第三步：配置构建和启动

Render 会自动检测语言。如果没检测到，手动配置：

| 设置项 | 值 |
|--------|-----|
| **Language** | Python |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app -b 0.0.0.0:$PORT` |

### 第四步：配置环境变量

1. 点击 **"Environment"** 部分
2. 添加环境变量：
   - `Key`: `OPENAI_API_KEY`
   - `Value`: `sk-xxxx-your-key`

### 第五步：部署

点击 **"Create Web Service"**，Render 会自动构建并部署。

部署完成后，你会获得一个 URL：
```
https://my-qa-agent.onrender.com
```

---

## 🧠 环境变量详解

### 什么是环境变量？

环境变量是操作系统级别的变量，程序运行时可以读取。它们的值不影响代码本身，适合存储敏感配置。

```bash
# 在终端设置（临时，当前会话有效）
export OPENAI_API_KEY=sk-xxxx

# 在 Python 中读取
import os
api_key = os.environ.get("OPENAI_API_KEY")
```

### 为什么不能用代码里写死的 Key？

```python
# ❌ 错误：API Key 写在代码里
client = OpenAI(api_key="sk-xxxxx-real-key")

# ✅ 正确：从环境变量读取
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
```

原因：
1. 代码会上传到 GitHub，Key 会泄露
2. 不同环境（开发/生产）可能用不同 Key
3. Key 可能需要更换，写死的话改代码很麻烦

### 本地开发时设置环境变量

**macOS / Linux：**

```bash
# 方法一：临时设置（当前终端窗口有效）
export OPENAI_API_KEY=sk-your-key

# 方法二：写入 ~/.bash_profile 或 ~/.zshrc（永久）
echo 'export OPENAI_API_KEY=sk-your-key' >> ~/.zshrc
source ~/.zshrc

# 方法三：使用 .env 文件 + python-dotenv
# .env 文件内容：
# OPENAI_API_KEY=sk-your-key
```

**Windows：**

```cmd
# 命令行设置
set OPENAI_API_KEY=sk-your-key
```

### 在代码中优雅处理缺失的 Key

```python
import os

api_key = os.environ.get("OPENAI_API_KEY")

if not api_key:
    raise ValueError(
        "OPENAI_API_KEY 环境变量未设置。\n"
        "请运行：export OPENAI_API_KEY=sk-your-key"
    )

client = OpenAI(api_key=api_key)
```

---

## 🧠 常见部署错误及解决

### 错误 1：Build Failed — ModuleNotFoundError

```
ModuleNotFoundError: No module named 'flask'
```

**原因**：`requirements.txt` 文件不存在或内容为空。

**解决**：
1. 确认 `requirements.txt` 文件存在且在项目根目录
2. 内容格式正确（每行一个包）
3. 重新推送到 GitHub 触发重建

### 错误 2：Application Failed to Respond

页面能打开但返回错误，或者加载很久后超时。

**原因**：
- `app.py` 中 `app.run()` 没有监听 `0.0.0.0`
- 端口配置错误

**解决**：确保 `app.py` 的运行配置：
```python
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))  # Railway/Render 用 PORT
    app.run(host="0.0.0.0", port=port, debug=False)
```

### 错误 3：H12 — Request Timeout

请求超过 30 秒被强制断开。

**原因**：API 调用超时（OpenAI 请求可能很慢）

**解决**：
- 添加超时配置
- 优化响应速度（缓存、减少 token）
- 使用异步处理

```python
client = OpenAI(
    api_key=api_key,
    timeout=30  # 30 秒超时
)
```

### 错误 4：服务能打开但 API 调用报错

前端能访问，但调用 `/api/chat` 时报错 500。

**排查步骤**：
1. 查看 Railway/Render 的日志
2. 确认环境变量 `OPENAI_API_KEY` 已正确设置
3. 确认 Key 有余额和权限

### 错误 5：404 Not Found

路由找不到。

**原因**：Flask 路由路径写错，或者静态文件路径问题。

**解决**：
- 检查 `@app.route('/api/chat')` 路径
- 确保 URL 前缀一致（不要忽多了或少了 `/`）

---

## 🧠 部署后的运维

### 查看日志

**Railway：**
- 点击项目 → `Deployments` → 选择部署 → `View Logs`

**Render：**
- 点击 Web Service → `Logs`

日志是排查问题的第一手资料。

### 监控健康状态

可以在应用中加一个健康检查端点：

```python
@app.route("/health")
def health():
    return {"status": "ok", "message": "Agent is running"}
```

### 重新部署

只需要 `git push`，CI/CD 会自动触发：
```bash
git add .
git commit -m "fix: update something"
git push
```

Railway/Render 检测到 GitHub 有新提交，会自动重新构建和部署。

### 设置自动重启

如果服务挂了，Railway 默认会自动重启。如果需要更可靠的监控，可以用 UptimeRobot 等免费监控服务定期 ping 你的 URL。

---

## 💻 代码：Day 06 部署配置示例

本项目的 `code.py` 包含所有必要的部署配置文件。

### 项目入口 app.py

```python
"""
Day 06: 第一次云端部署 — Flask Agent 部署配置
"""

import os

PORT = int(os.environ.get("PORT", 5001))
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

# Flask 应用初始化
app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["JSON_AS_ASCII"] = False

# ... 路由和业务逻辑 ...

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
```

### requirements.txt

```
flask>=2.3.0
flask-cors>=4.0.0
openai>=1.0.0
gunicorn>=21.0.0
python-dotenv>=1.0.0
```

### Procfile（Railway / Heroku）

```
web: gunicorn app:app -b 0.0.0.0:$PORT -w 4 --timeout 30
```

### railway.json（Railway 配置）

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "numReplicas": 1,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyLimit": 5
  }
}
```

---

## 📝 部署检查清单

每次部署前，对照检查以下内容：

- [ ] `app.py` 存在且包含 `app = Flask(...)` 和路由定义
- [ ] `app.py` 中 `app.run(host="0.0.0.0", port=PORT)` 正确
- [ ] `requirements.txt` 存在且包含所有依赖
- [ ] `Procfile` 存在（Railway/Heroku）或 Start Command 正确（Render）
- [ ] `.gitignore` 包含 `.env` 和敏感文件
- [ ] 代码已推送到 GitHub
- [ ] 部署平台的环境变量已配置 `OPENAI_API_KEY`
- [ ] 构建成功，无错误
- [ ] 用生成的 URL 测试访问

---

## 🔍 今日总结

我们学习了：

1. **本地开发 vs 云端部署**：本地只能自己访问，部署后全球可达
2. **Railway 部署流程**：GitHub → Railway → 配置环境变量 → 访问
3. **Render 部署流程**：类似 Railway，但配置更手动
4. **环境变量**：管理 API Key 等敏感信息的正确方式
5. **常见错误**：ModuleNotFoundError、端口配置、超时等
6. **部署后运维**：查看日志、健康检查、重新部署

**Day 06 关键配置：**

```bash
# requirements.txt
flask>=2.3.0
gunicorn>=21.0.0

# Procfile
web: gunicorn app:app -b 0.0.0.0:$PORT -w 4

# 环境变量（平台配置）
OPENAI_API_KEY=sk-your-key
PORT=8000
```

**Day 05 中 Flask 应用的最小改造：**

```python
# app.py 中
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)
```

---

## 🚀 明天预告

Day 07 我们将学习 **前端界面开发**：用 HTML/CSS/JavaScript 构建一个美观的 AI Agent 界面，让你的 Bot 不再是命令行里的文字，而是一个有设计感的网页应用！

---

## 📌 参考链接

- [Railway 官方文档](https://docs.railway.app)
- [Render 官方文档](https://render.com/docs)
- [Gunicorn 配置指南](https://docs.gunicorn.org/en/stable/configure.html)
- [12-Factor App（云原生应用最佳实践）](https://12factor.net/zh_cn/)


---

## 🐛 常见问题与解决方案

### 1. 部署后显示 "Application Error"
**问题:** Railway/Render 上显示 Application Error，本地完全正常。

**排查步骤:**
```bash
# 1. 检查端口 - Railway/Render 通过 PORT 环境变量指定端口
app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5001)))
```

**KEY INSIGHT:** 本地开发你写死了端口，云端平台动态分配端口。必须用 `os.environ.get('PORT')` 读取，不能硬编码！

---

### 2. 环境变量在平台上没生效
**问题:** `OPENAI_API_KEY` 在本地设置了能跑，部署到云端就报错。

**原因:** 本地的 `.env` 文件不会被上传到 GitHub，所以云端根本没拿到 key。

**解决:**
```bash
# 方案1：直接在平台上设置（推荐，最安全）
# Railway: Variables -> New Variable -> OPENAI_API_KEY = sk-xxx
# Render: Environment -> Environment Variables
```

---

### 3. H12/H15 超时错误（Railway特有）
**问题:** Railway 返回 H12 或 H15 错误。

| 错误码 | 含义 | 解决方法 |
|--------|------|----------|
| H12 | 请求超时（30秒） | 增加超时配置 |
| H15 | 连接空闲超时 | 添加keep-alive |

**解决:**
```python
@app.route('/health')
def health():
    return {'status': 'ok'}, 200
```

---

### 4. 再次git push没有自动更新
**问题:** 代码更新了，但线上版本还是旧的。

**原因:** 没有配置自动部署。

**解决:**
```bash
# 确保 Railway 开启了 auto-deploy
# Railway Dashboard -> 你的项目 -> Settings -> Deploy -> Auto Deploy = ON
```

---

### 5. Gunicorn 启动但马上崩溃
**问题:** `gunicorn app:app` 在本地能跑，Railway上报错。

**原因:** gunicorn 不在 requirements.txt 里。

**解决:** 确保 `requirements.txt` 包含 `gunicorn>=20.0.0`


---

## ✅ 验收标准

完成今日学习后，你应能满足以下所有标准：

### 基础理解
- [ ] 能解释"云端部署"和"本地运行"的本质区别
- [ ] 能说出 Railway/Render 的核心特点和适用场景
- [ ] 能描述 `.env` 文件的作用，以及为什么不能提交到 GitHub

### 代码能力
- [ ] 能正确配置 `requirements.txt`（包含所有依赖）
- [ ] 能正确编写 `Procfile`（或 `railway.json`）
- [ ] 能在 Railway/Render 上正确设置环境变量

### 运行验证
- [ ] 在 Railway/Render 上部署后，应用能正常访问
- [ ] 设置了 `OPENAI_API_KEY` 后，Bot 能回答真实问题
- [ ] 没有设置 API Key 时，应用展示友好的 Demo 提示

### 进阶挑战
- [ ] 能配置自定义域名（CNAME 记录）
- [ ] 能查看和分析部署日志（排查错误）
- [ ] 能设置 health check 路由（`/health`）
