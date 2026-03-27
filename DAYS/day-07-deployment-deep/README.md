# 🎯 Day 7：部署深化 — 日志、监控、域名

> **今日目标：掌握生产级部署：看日志、绑定域名、配置HTTPS**

---

## 📊 为什么要看日志？

### 日志是什么？

**日志（Log）** = 程序运行时记录的信息

就像飞机的"黑匣子"，记录了：
- 发生了什么
- 什么时候发生
- 是谁导致的

### 为什么日志重要？

| 场景 | 没有日志 | 有日志 |
|------|---------|--------|
| Bot不回答问题 | "坏了，不知道为什么" | "API调用失败：Key过期" |
| 网站打不开 | "不知道" | "端口5000连接被拒绝" |
| 用户报错 | "怎么复现？" | 查看日志就知道了 |

### 日志级别

```
DEBUG   - 调试信息（开发时用）
INFO    - 一般信息（正常运行）
WARNING - 警告（可能有问题）
ERROR   - 错误（需要处理）
CRITICAL - 严重错误（服务可能挂了）
```

---

## 🔍 Railway/Render日志查看方法

### Railway日志

1. 打开 Railway Dashboard
2. 选择你的项目
3. 点击 "Deployments" 标签
4. 选择一个部署
5. 点击 "View Logs"

### Render日志

1. 打开 Render Dashboard
2. 选择你的 Service
3. 点击 "Logs" 标签

### 常用日志命令

```bash
# Railway CLI查看实时日志
railway logs

# 查看最近100行
railway logs --tail 100
```

---

## 🌐 域名是什么，如何绑定？

### 什么是域名？

| IP地址 | 域名 |
|--------|------|
| 192.168.1.1 | 像门牌号 |
| 35.186.245.50 | 像一串数字门牌 |
| api.example.com | 像"小明家"这个称呼 |

域名就是网站的"名字"，方便记忆！

### 什么是CNAME记录？

```
CNAME = Canonical Name（规范名）

把你的域名 → 指向Railway的域名
api.mysite.com  →  my-project.railway.app
```

### 如何在Railway绑定自定义域名

1. Railway项目 → Settings → Domains
2. 添加你的域名（如：`chat.mysite.com`）
3. 在你的域名服务商添加CNAME记录：
   ```
   主机记录: chat
   记录类型: CNAME
   记录值: my-project.railway.app
   ```
4. 等待DNS传播（几分钟到48小时）

### DNS设置示例

以阿里云为例：

| 主机记录 | 记录类型 | 记录值 |
|---------|---------|--------|
| chat | CNAME | my-project.railway.app |
| www | CNAME | my-project.railway.app |

---

## 🔒 HTTPS为什么重要？

### HTTP vs HTTPS

| HTTP | HTTPS |
|------|-------|
| 明文传输 | 加密传输 |
| 不安全 🔓 | 安全 🔒 |
| 浏览器显示"不安全" | 浏览器显示锁标志 |

### 为什么Chrome强制要求HTTPS？

1. **保护隐私** - 防止别人偷看你的数据
2. **防止篡改** - 防止中间人攻击
3. **身份验证** - 证明你是真实的网站

### Railway自动配置HTTPS

好消息：Railway/Render会自动为你配置免费的SSL证书！

你只需要：
1. 添加自定义域名
2. 等待DNS生效
3. HTTPS自动生效！

---

## 💻 今日代码任务：给Bot配置自定义域名

### 目标

1. 在Railway配置自定义域名
2. 验证HTTPS是否生效
3. 测试通过自定义域名访问


# ============================================
# 📖 部署步骤详解 — 手把手操作指南
# ============================================

## 🚂 Railway部署深度指南

### 第一步：连接GitHub仓库

1. 登录 [Railway](https://railway.app)（用GitHub账号）
2. 点击 "New Project" → "Deploy from GitHub repo"
3. 选择你的 Agent 仓库
4. Railway会自动检测到 `railway.json` 或 `Procfile`

**💡 KEY INSIGHT：** Railway的"热部署"特性：
- 每次push到main分支，自动触发新部署
- 不用手动上传代码，git push = 部署完成
- 部署失败不会影响旧版本，实现"零 downtime"更新

### 第二步：配置环境变量

1. 进入项目 → "Variables" 标签
2. 添加关键变量：

```
OPENAI_API_KEY=sk-xxxxx        # 你的API Key
FLASK_ENV=production           # 生产环境模式
LOG_LEVEL=INFO                 # 日志级别
```

**⚠️ 重要：** API Key等敏感信息必须放在环境变量里，绝不能硬编码！

**💡 KEY INSIGHT — 12-Factor App原则：**
> "应用的配置在不同部署（staging、production、developer）间会有差异，
> 所以要把配置从代码中剥离出来，用环境变量传递。"

### 第三步：配置启动命令

Railway会自动检测Flask，通常不需要手动配置。但如果有特殊需求：

1. 创建 `Procfile`（无扩展名）：
```
web: gunicorn app:app --bind 0.0.0.0:$PORT --workers 4
```
2. Railway会读取这个文件，使用gunicorn代替Flask开发服务器

**💡 为什么用 gunicorn？**
- Flask内置服务器是"开发级"，不适合生产
- gunicorn是WSGI HTTP Server，支持多worker
- 多worker可以处理并发请求，不容易卡死


## 🌐 域名配置详解

### 什么是DNS？

DNS（Domain Name System）= 互联网的"电话簿"

```
用户输入: api.mysite.com
       ↓
   DNS查询
       ↓
找到对应的IP地址: 35.186.245.50
       ↓
连接到服务器
```

### CNAME记录详解

CNAME（Canonical Name）= "别名记录"，把你的域名指向另一个域名：

```
api.mysite.com (你的域名)
       ↓ CNAME
my-agent.railway.app (Railway分配的域名)
       ↓ DNS查找
35.186.245.50 (Railway服务器IP)
```

### 具体配置步骤（以阿里云为例）

1. 登录阿里云控制台 → "云解析DNS"
2. 选择你的域名
3. 点击"添加记录"：

| 主机记录 | 记录类型 | 记录值 | TTL |
|---------|---------|--------|-----|
| api | CNAME | my-agent.railway.app | 10分钟 |

4. 保存后等待生效

### DNS传播时间

DNS修改不是"立即生效"的，需要传播到全球DNS服务器：

| 时间 | 生效情况 |
|------|---------|
| 0-5分钟 | 本地DNS缓存可能已更新 |
| 5-30分钟 | 大多数用户可以访问 |
| 24-48小时 | 极少数缓存较长的地区 |

**💡 加速DNS生效的方法：**
```bash
# Windows
ipconfig /flushdns

# macOS/Linux
sudo dscacheutil -flushcache

# 验证DNS是否生效
nslookup api.mysite.com
dig api.mysite.com
```


## 🔒 HTTPS与SSL证书

### HTTPS工作原理

HTTPS = HTTP + TLS（Transport Layer Security）

```
浏览器                              服务器
  |                                    |
  |------- 1. 发起HTTPS请求 --------->|
  |                                    |
  |<------ 2. 发送SSL证书 -------------|  （包含公钥、域名信息）
  |                                    |
  |------- 3. 验证证书有效性 --------->|
  |         （检查颁发者、有效期等）      |
  |                                    |
  |------- 4. 发送加密后的HTTP请求 ---->|  （用公钥加密对称密钥）
  |                                    |
  |<------ 5. 返回加密响应 ------------|  （用对称密钥加密）
  |                                    |
```

### Railway自动HTTPS

Railway/Render使用 Let's Encrypt 自动申请免费SSL证书：

1. 你添加自定义域名
2. Railway检测到CNAME记录
3. 自动向 Let's Encrypt 申请证书
4. 自动配置Nginx反向代理
5. HTTPS生效

**💡 证书自动续期：** Let's Encrypt证书有效期90天，Railway会自动续期，不用你操心。

### 常见HTTPS问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 证书申请失败 | DNS未生效 | 等待DNS传播 |
| 证书申请失败 | 域名被Cloudflare代理 | 临时关闭代理 |
| HTTPS不生效 | 混合内容 | 确保所有资源用HTTPS |


## 📊 Nginx配置详解（进阶）

### 什么是Nginx？

Nginx = "反向代理服务器"，站在Flask前面处理所有HTTP请求：

```
用户请求 → Nginx（端口80/443）→ Flask（端口5000）
                ↓
         处理静态文件
         SSL加密
         负载均衡
         缓存
```

### Railway的Nginx配置（如果你需要自定义）

在项目根目录创建 `nginx.conf`：

```nginx
server {
    listen 80;
    server_name api.mysite.com;

    # 重定向到HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.mysite.com;

    # SSL证书（Railway自动配置，不需要手动写）
    # ssl_certificate /etc/nginx/ssl/cert.pem;
    # ssl_certificate_key /etc/nginx/ssl/key.pem;

    # 请求体大小限制（上传文件用）
    client_max_body_size 10M;

    # 超时设置
    proxy_connect_timeout 60s;
    proxy_read_timeout 60s;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 502/504错误排查

| 错误 | 含义 | 排查步骤 |
|------|------|---------|
| 502 Bad Gateway | Nginx找不到Flask | 检查Flask是否启动、端口是否正确 |
| 504 Gateway Timeout | Flask响应超时 | 增加超时时间或优化Flask代码 |
| 500 Internal Server Error | Flask内部错误 | 查看日志 |

**💡 KEY INSIGHT：502是最常见的部署错误**
大多数502是因为Flask应用启动失败，但Nginx已经启动。
→ 先看日志，确认Flask是否成功启动！


## 📋 完整部署检查清单

按照这个清单一步步操作，确保没有遗漏：

```
□ 1. 代码准备
  □ 代码推送到GitHub
  □ 创建 requirements.txt（pip freeze > requirements.txt）
  □ 创建 Procfile（web: gunicorn app:app）
  □ 创建 railway.json（可选，用于自定义配置）

□ 2. Railway配置
  □ 连接GitHub仓库
  □ 添加环境变量（OPENAI_API_KEY等）
  □ 检查启动命令是否正确
  □ 首次部署成功

□ 3. 日志验证
  □ 查看Railway日志
  □ 确认应用启动无ERROR
  □ 测试API端点响应正常

□ 4. 域名配置
  □ 在域名服务商添加CNAME记录
  □ 等待DNS传播（nslookup验证）
  □ 在Railway添加自定义域名

□ 5. HTTPS验证
  □ 确认HTTPS证书已申请
  □ 用 https:// 访问域名
  □ 测试Mixed Content（是否有非HTTPS资源）

□ 6. 生产验证
  □ 用不同浏览器测试
  □ 用手机测试
  □ 检查响应时间是否可接受
```

---

## ✅ 验收标准

1. ✅ 能查看Railway/Render的日志
2. ✅ 理解什么是域名和CNAME记录
3. ✅ 能在Railway绑定自定义域名
4. ✅ 理解HTTPS的工作原理
5. ✅ 掌握基本的故障排查方法

---

## 🐛 常见坑与解决方案

### 坑1：DNS传播延迟

**问题**：改了DNS，但网站打不开

**原因**：DNS需要时间传播到全球（最长48小时）

**解决方法**：
```bash
# 检查DNS是否生效
nslookup chat.mysite.com

# 或使用在线工具
# https://dnschecker.org/
```

### 坑2：日志显示"Connection refused"

**问题**：访问网站显示连接被拒绝

**排查步骤**：
1. 检查应用是否启动成功
2. 检查端口配置是否正确
3. 检查Railway环境变量

### 坑3：证书申请失败

**问题**：自定义域名HTTPS不生效

**解决方法**：
1. 确认DNS已正确配置
2. 等待10-30分钟让证书申请
3. 检查域名是否在Cloudflare等代理后（可能需要关闭代理）

### 坑4：内存超限

Railway免费版有内存限制，超出会被杀：

```
Killed (exit code 137 或 OOMKilled)
```

**解决方法**：
- 优化代码，减少内存占用
- 升级到付费版

---

## 📚 练习题

```
📚 练习1：日志分析

场景：你的Bot昨晚突然不回答问题了。
请在Railway日志中找到问题原因，并写出解决步骤。

已知日志片段：
[2024-01-15 03:12:01] INFO: Bot started on port 5000
[2024-01-15 03:12:02] INFO: Connected to OpenAI API
[2024-01-15 08:45:33] ERROR: Connection timeout to OpenAI API
[2024-01-15 08:45:34] ERROR: Retrying... attempt 1/3
[2024-01-15 08:45:44] ERROR: Connection timeout to OpenAI API
[2024-01-15 08:45:45] ERROR: Retrying... attempt 2/3
[2024-01-15 08:45:55] ERROR: Connection timeout to OpenAI API
[2024-01-15 08:45:56] CRITICAL: Max retries exceeded. Bot stopped.

问题：
1. 什么时间Bot停止服务的？
2. 可能的原因是什么？
3. 怎么防止再次发生？


📚 练习2：域名故障排查

场景：用户说访问 api.example.com 显示"无法访问"。

请按顺序写出排查步骤：
1. 首先做什么？
2. 然后做什么？
3. 如果DNS已生效，接下来检查什么？
4. 如果证书申请失败，可能的原因？


📚 练习3：设计日志系统

为你的Bot设计一个结构化日志系统：

1. 用Python的logging模块配置
2. 日志格式：[时间] [级别] [模块] 消息
3. 同时输出到：
   - 标准输出（Railway日志）
   - 文件（按天切割）
4. 不同级别的日志输出到不同文件：
   - ERROR及以上的日志单独记录
5. 日志文件最多保留30天

提示：
```python
import logging
from logging.handlers import TimedRotatingFileHandler
import os

# 创建logs目录
os.makedirs("logs", exist_ok=True)

# 配置日志
logger = logging.getLogger("bot")
logger.setLevel(logging.DEBUG)

# 控制台处理器
console = logging.StreamHandler()
console.setLevel(logging.INFO)

# 文件处理器（按天切割，保留30天）
file_handler = TimedRotatingFileHandler(
    "logs/bot.log",
    when="midnight",
    backupCount=30
)
file_handler.setLevel(logging.DEBUG)

# 格式化
formatter = logging.Formatter(
    "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s"
)
console.setFormatter(formatter)
file_handler.setFormatter(formatter)

logger.addHandler(console)
logger.addHandler(file_handler)
```


📚 练习4（挑战）：实现健康检查端点

为Bot添加一个健康检查接口，供监控服务使用：

```
GET /health
```

返回：
```json
{
  "status": "healthy",
  "uptime_seconds": 3600,
  "total_requests": 1500,
  "error_rate": 0.02,
  "last_error": null,
  "version": "1.0.0"
}
```

当以下情况时返回 unhealthy：
- 5分钟内错误率 > 10%
- 最近一次错误发生在1分钟内
- 应用重启后未满60秒

在Railway配置健康检查：
- 路径：/health
- 间隔：30秒
- 超时：10秒


📚 练习5：配置告警

场景：你希望Bot出错时能收到通知。

实现一个简单的错误告警系统：

1. 当日志出现ERROR级别时，发送告警
2. 告警方式（选一个）：
   - 打印到特殊日志文件
   - 发送webhook请求
   - 写入错误队列
3. 告警内容包含：
   - 错误级别
   - 错误消息
   - 发生时间
   - 完整的堆栈信息

提示webhook格式：
```python
import requests

def send_alert(error_message: str, severity: str):
    webhook_url = os.environ.get("ALERT_WEBHOOK_URL")
    if not webhook_url:
        return
    
    payload = {
        "text": f"[{severity}] Bot Error",
        "details": error_message,
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        requests.post(webhook_url, json=payload, timeout=5)
    except Exception as e:
        print(f"Failed to send alert: {e}")
```
```


## 📚 拓展阅读

1. **Railway日志文档**
   https://docs.railway.app/develop/logs

2. **Railway自定义域名**
   https://docs.railway.app/domains

3. **DNS工作原理**
   https://www.cloudflare.com/learning/dns/what-is-dns/

4. **Let's Encrypt（免费SSL）**
   https://letsencrypt.org/

5. **Flask日志配置**
   https://flask.palletsprojects.com/en/2.0.x/logging/

---

## 📝 今日小结

| 概念 | 记住一句话 |
|------|-----------|
| 日志 | 程序运行时的"黑匣子"，出问题必看 |
| Railway Logs | 查看实时运行状态 |
| 域名 | 网站的"名字"，方便记忆 |
| CNAME | 把你的域名指向Railway |
| HTTPS | 加密传输，Chrome强制要求 |
| SSL证书 | 网站的身份证明，Railway自动配置 |
| DNS传播 | 全球更新需要时间（几分钟-48小时）|

---

## 🎓 Week 1 总结

恭喜你完成了 **AI Agent开发者21天修炼** 的第一周！

### 你学到了

| Day | 主题 | 核心技能 |
|-----|------|---------|
| 1 | Python面向对象 | 用类封装Agent |
| 2 | HTTP与API调用 | 让Agent调用外部服务 |
| 3 | JSON数据处理 | 解析和构造数据 |
| 4 | OpenAI API | 调用GPT进行对话 |
| 5 | Flask Web | 给Bot做Web界面 |
| 6 | 云端部署 | 部署到Railway |
| 7 | 生产级部署 | 日志、域名、HTTPS |

### 下周预告

Week 2 将进入 **Agent能力强化**：
- 🔄 多Agent协作
- 🛠️ Agent工具调用
- 📚 知识库与向量检索
- 🔧 Prompt工程进阶
- ...

**继续加油！🚀**
