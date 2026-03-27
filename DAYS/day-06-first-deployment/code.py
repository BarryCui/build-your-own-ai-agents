"""
Day 06: 第一次云端部署 — Flask Agent 部署配置完整示例

本文件包含将 Flask Agent 部署到 Railway/Render 所需的全部配置文件。

文件结构：
    code.py          — 主应用 + 部署说明（本文件）
    requirements.txt — Python 依赖列表（见下方配置区）
    Procfile         — Railway/Heroku 启动命令（见下方配置区）
    railway.json     — Railway 配置文件（见下方配置区）

部署流程概述：
    1. 准备代码并推送到 GitHub
    2. Railway: railway.app → New Project → Deploy from GitHub
    3. Render:  render.com → New → Web Service → 连接 GitHub
    4. 配置环境变量 OPENAI_API_KEY
    5. 等待自动构建，访问生成的 URL

作者：AI Agent 课程
版本：1.0.0
"""

import os
import sys

# ============================================================================
# PART 1: 配置文件区（部署时需要的配置文件）
# 将这些内容分别保存为独立文件即可
# ============================================================================

# --------------------------------------------------------------------------
# requirements.txt — Python 依赖列表
# 保存为: requirements.txt
# --------------------------------------------------------------------------
REQUIREMENTS_TXT = """
flask>=2.3.0
flask-cors>=4.0.0
openai>=1.0.0
gunicorn>=21.0.0
python-dotenv>=1.0.0
"""

# --------------------------------------------------------------------------
# Procfile — Railway / Heroku 启动命令
# 保存为: Procfile（无扩展名）
# --------------------------------------------------------------------------
PROCFILE = """
web: gunicorn app:app -b 0.0.0.0:$PORT -w 4 --timeout 30
"""

# --------------------------------------------------------------------------
# railway.json — Railway 平台配置
# 保存为: railway.json
# --------------------------------------------------------------------------
RAILWAY_JSON = """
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
"""

# --------------------------------------------------------------------------
# render.yaml — Render 平台配置（可选）
# 保存为: render.yaml
# --------------------------------------------------------------------------
RENDER_YAML = """
# render.yaml — Render 平台配置文件
# 保存为: render.yaml
# Render 会自动识别并使用此配置

services:
  - type: web
    name: my-qa-agent
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app -b 0.0.0.0:$PORT
    envVars:
      - key: OPENAI_API_KEY
        sync: false  # 不同步到 GitHub，需要在 Render Dashboard 设置
"""


# ============================================================================
# PART 2: Flask 应用入口示例
# ============================================================================

# 以下是一个完整的 Flask 应用模板，可以直接使用或修改
# 保存为 app.py 并确保 app = Flask(...) 这一行存在（gunicorn 需要）

EXAMPLE_APP_PY = '''
"""
Flask Q&A Agent 应用入口

关键点：
1. app = Flask(__name__)  ← gunicorn 会寻找这个 app 对象
2. host="0.0.0.0"         ← 让服务可从外部访问
3. port=PORT（从环境变量） ← Railway/Render 会动态分配端口
"""

import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

# --------------------------------------------------------------------------
# 应用初始化
# --------------------------------------------------------------------------

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)  # 允许跨域请求（前后端分离部署时需要）

# --------------------------------------------------------------------------
# 配置
# --------------------------------------------------------------------------

PORT = int(os.environ.get("PORT", 5001))
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

# 加载 .env 文件中的环境变量（本地开发用）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 生产环境通常不用 dotenv

API_KEY = os.environ.get("OPENAI_API_KEY")
if not API_KEY:
    print("⚠️  WARNING: OPENAI_API_KEY 环境变量未设置")

# --------------------------------------------------------------------------
# 路由
# --------------------------------------------------------------------------

@app.route("/")
def index():
    """首页"""
    return render_template("index.html")

@app.route("/health")
def health():
    """健康检查端点 — 部署平台用于确认服务是否正常"""
    return {"status": "ok", "message": "Agent is running"}

@app.route("/api/chat", methods=["POST"])
def chat():
    """问答接口"""
    data = request.get_json()
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "问题不能为空"}), 400

    if not API_KEY:
        return jsonify({
            "answer": "⚠️ 服务端未配置 OPENAI_API_KEY，请联系管理员。"
        })

    # 这里调用 OpenAI API
    # （省略具体实现，参考 Day 04 的 QABot）
    try:
        from openai import OpenAI
        client = OpenAI(api_key=API_KEY)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是一个有帮助的AI助手。"},
                {"role": "user", "content": question}
            ],
            max_tokens=500,
        )
        answer = response.choices[0].message.content
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------------------------------
# 启动
# --------------------------------------------------------------------------

if __name__ == "__main__":
    print(f"🚀 启动服务: http://0.0.0.0:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
'''


# ============================================================================
# PART 3: 环境变量配置说明
# ============================================================================

ENV_SETUP_GUIDE = """
╔══════════════════════════════════════════════════════════════════╗
║                    环境变量配置说明                                 ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ⚠️  重要：API Key 不能写在代码里！                                ║
║  正确做法是通过环境变量注入，代码只负责读取。                        ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║  本地开发环境设置                                                 ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  macOS / Linux:                                                  ║
║                                                                  ║
║    # 临时设置（当前终端窗口有效）                                   ║
║    export OPENAI_API_KEY=sk-your-key-here                         ║
║                                                                  ║
║    # 永久设置（写入配置文件）                                       ║
║    echo 'export OPENAI_API_KEY=sk-your-key' >> ~/.zshrc           ║
║    source ~/.zshrc                                                ║
║                                                                  ║
║    # 使用 .env 文件（推荐，项目内）                                  ║
║    # 在项目根目录创建 .env 文件：                                    ║
║    #   OPENAI_API_KEY=sk-your-key-here                             ║
║    # 然后代码中用 python-dotenv 加载：                               ║
║    #   from dotenv import load_dotenv                              ║
║    #   load_dotenv()                                                ║
║                                                                  ║
║  Windows (CMD):                                                  ║
║    set OPENAI_API_KEY=sk-your-key-here                            ║
║                                                                  ║
║  Windows (PowerShell):                                           ║
║    $env:OPENAI_API_KEY="sk-your-key-here"                         ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║  部署平台设置                                                     ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Railway (railway.app):                                          ║
║    1. 打开项目 Dashboard                                           ║
║    2. 点击 Variables 标签                                         ║
║    3. 点击 New Variable                                           ║
║    4. Name:  OPENAI_API_KEY                                       ║
║    5. Value: sk-your-actual-key                                  ║
║    6. 点击 Add                                                    ║
║                                                                  ║
║  Render (render.com):                                             ║
║    1. 打开 Web Service                                             ║
║    2. 点击 Environment                                             ║
║    3. 在 Secret Environment Variables 添加                         ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║  验证配置是否生效                                                 ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  运行以下命令检查环境变量是否正确设置：                             ║
║                                                                  ║
║    # Linux/macOS                                                  ║
║    echo $OPENAI_API_KEY                                           ║
║    # 应该输出你的 key（sk-xxx...）                                  ║
║                                                                  ║
║    # Windows CMD                                                   ║
║    echo %OPENAI_API_KEY%                                          ║
║                                                                  ║
║    # 在 Python 中验证                                               ║
║    python -c "import os; print(os.environ.get('OPENAI_API_KEY'))" ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""


# ============================================================================
# PART 4: 部署流程详解
# ============================================================================

DEPLOYMENT_STEPS = """
╔══════════════════════════════════════════════════════════════════╗
║                  Railway 部署详细步骤                              ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Step 1: 准备代码并推送到 GitHub                                  ║
║  ─────────────────────────────────────────────────────────────── ║
║                                                                  ║
║    # 1. 创建 .gitignore 排除敏感文件                                ║
║    echo ".env" >> .gitignore                                      ║
║    echo "__pycache__/" >> .gitignore                              ║
║    echo "*.pyc" >> .gitignore                                     ║
║                                                                  ║
║    # 2. 初始化并提交                                               ║
║    git init                                                       ║
║    git add .                                                      ║
║    git commit -m "feat: Flask Q&A Agent ready for deployment"    ║
║                                                                  ║
║    # 3. 推送到 GitHub                                              ║
║    git remote add origin https://github.com/YOU/repo.git         ║
║    git push -u origin main                                        ║
║                                                                  ║
║  Step 2: 在 Railway 创建项目                                      ║
║  ─────────────────────────────────────────────────────────────── ║
║                                                                  ║
║    1. 访问 https://railway.app                                    ║
║    2. 点击 "Sign Up" 用 GitHub 账号登录                           ║
║    3. Dashboard 点击 "New Project"                               ║
║    4. 选择 "Deploy from GitHub repo"                             ║
║    5. 授权 GitHub（如果需要）                                     ║
║    6. 选择你的仓库                                                 ║
║                                                                  ║
║  Step 3: 配置环境变量                                             ║
║  ─────────────────────────────────────────────────────────────── ║
║                                                                  ║
║    1. 项目创建后，点击 "Variables" 标签                           ║
║    2. 点击 "New Variable"                                        ║
║    3. 添加:                                                        ║
║       Name:  OPENAI_API_KEY                                      ║
║       Value: sk-your-actual-key                                   ║
║    4. 点击 Add                                                     ║
║                                                                  ║
║  Step 4: 等待部署完成                                             ║
║  ─────────────────────────────────────────────────────────────── ║
║                                                                  ║
║    1. Railway 会自动检测 Python 项目                               ║
║    2. 自动安装依赖（从 requirements.txt）                          ║
║    3. 自动运行 Procfile 中的启动命令                              ║
║    4. 部署成功后，会生成一个 .railway.app 域名                     ║
║                                                                  ║
║  Step 5: 验证部署                                                 ║
║  ─────────────────────────────────────────────────────────────── ║
║                                                                  ║
║    1. 点击生成的 URL 访问你的应用                                  ║
║    2. 访问 /health 检查健康状态                                    ║
║    3. 测试 /api/chat 接口                                         ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""


# ============================================================================
# PART 5: 常见错误排查
# ============================================================================

TROUBLESHOOTING = """
╔══════════════════════════════════════════════════════════════════╗
║                    常见部署错误排查                                ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ❌ 错误: ModuleNotFoundError: No module named 'flask'            ║
║  ─────────────────────────────────────────────────────────────── ║
║  原因: requirements.txt 缺失或为空                                 ║
║  解决: 确认 requirements.txt 存在且包含 flask                      ║
║                                                                  ║
║  ❌ 错误: H12 Request Timeout                                     ║
║  ─────────────────────────────────────────────────────────────── ║
║  原因: 请求超过 30 秒超时                                          ║
║  解决:                                                              ║
║    1. 添加超时配置: gunicorn --timeout 60                         ║
║    2. 检查 API 调用是否卡住                                        ║
║    3. 考虑异步处理                                                 ║
║                                                                  ║
║  ❌ 错误: Application failed to respond / H15                     ║
║  ─────────────────────────────────────────────────────────────── ║
║  原因: 端口配置错误，Procfile 中端口不是 $PORT                     ║
║  解决: Procfile 中使用 -b 0.0.0.0:$PORT 而不是写死端口             ║
║                                                                  ║
║  ❌ 错误: 页面显示 500 Internal Server Error                       ║
║  ─────────────────────────────────────────────────────────────── ║
║  原因: 可能是 API Key 未设置或无效                                 ║
║  解决:                                                              ║
║    1. 查看平台日志定位具体错误                                     ║
║    2. 确认 OPENAI_API_KEY 已正确设置                              ║
║    3. 确认 API Key 有余额                                         ║
║                                                                  ║
║  ❌ 错误: 404 Not Found                                           ║
║  ─────────────────────────────────────────────────────────────── ║
║  原因: 路由路径不匹配                                              ║
║  解决:                                                              ║
║    1. 检查 @app.route 装饰器路径                                   ║
║    2. 检查前端请求的 URL 是否正确                                  ║
║    3. 检查静态文件路径                                             ║
║                                                                  ║
║  ✅ 调试技巧: 查看实时日志                                         ║
║  ─────────────────────────────────────────────────────────────── ║
║    Railway: 项目 → Deployments → 点击部署 → View Logs            ║
║    Render:  Web Service → Logs                                    ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""


# ============================================================================
# PART 6: 完整部署配置生成
# ============================================================================

def print_config_files():
    """打印所有配置文件内容"""
    print("\n" + "=" * 70)
    print("📁 requirements.txt — Python 依赖列表")
    print("=" * 70)
    print(REQUIREMENTS_TXT)

    print("\n" + "=" * 70)
    print("📁 Procfile — Railway/Heroku 启动命令（无扩展名）")
    print("=" * 70)
    print(PROCFILE.strip())

    print("\n" + "=" * 70)
    print("📁 railway.json — Railway 配置文件")
    print("=" * 70)
    print(RAILWAY_JSON.strip())

    print("\n" + "=" * 70)
    print("📁 render.yaml — Render 配置文件（可选）")
    print("=" * 70)
    print(RENDER_YAML.strip())


def save_config_files():
    """将配置文件保存为独立文件"""
    import os

    output_dir = "deployment_config"
    os.makedirs(output_dir, exist_ok=True)

    files = {
        "requirements.txt": REQUIREMENTS_TXT.strip(),
        "Procfile": PROCFILE.strip(),
        "railway.json": RAILWAY_JSON.strip(),
        "render.yaml": RENDER_YAML.strip(),
        "app_example.py": EXAMPLE_APP_PY.strip(),
    }

    for filename, content in files.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content + "\n")
        print(f"✅ 已保存: {filepath}")

    print(f"\n📂 所有配置文件已保存到 {output_dir}/ 目录")
    print("   将这些文件复制到你的项目根目录即可")


# ============================================================================
# 主入口
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Day 06: Flask Agent 云端部署配置工具"
    )
    parser.add_argument(
        "--print", "-p",
        action="store_true",
        help="打印所有配置文件内容"
    )
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="将配置文件保存为独立文件"
    )
    parser.add_argument(
        "--env", "-e",
        action="store_true",
        help="显示环境变量配置说明"
    )
    parser.add_argument(
        "--steps",
        action="store_true",
        help="显示 Railway 部署详细步骤"
    )
    parser.add_argument(
        "--help-deploy",
        action="store_true",
        help="显示完整部署帮助（包含所有信息）"
    )

    args = parser.parse_args()

    if args.help_deploy:
        print("\n" + "=" * 70)
        print("🚀 Day 06: 第一次云端部署 — 完整帮助")
        print("=" * 70)
        print(ENV_SETUP_GUIDE)
        print(DEPLOYMENT_STEPS)
        print(TROUBLESHOOTING)

    elif args.print:
        print_config_files()

    elif args.save:
        save_config_files()

    elif args.env:
        print(ENV_SETUP_GUIDE)

    elif args.steps:
        print(DEPLOYMENT_STEPS)

    else:
        print("\n" + "=" * 70)
        print("🚀 Day 06: Flask Agent 部署配置工具")
        print("=" * 70)
        print("\n用法:")
        print("  python code.py --print        # 打印所有配置文件")
        print("  python code.py --save         # 保存配置文件到 deployment_config/")
        print("  python code.py --env          # 显示环境变量配置说明")
        print("  python code.py --steps        # 显示 Railway 部署步骤")
        print("  python code.py --help-deploy  # 显示完整帮助信息")
        print("\n" + "-" * 70)
        print("快速开始:")
        print("  1. python code.py --save      # 保存配置文件")
        print("  2. 复制 deployment_config/* 到你的项目")
        print("  3. 将代码推送到 GitHub")
        print("  4. 在 Railway/Render 创建项目并连接仓库")
        print("  5. 设置 OPENAI_API_KEY 环境变量")
        print("  6. 等待自动部署完成！")
        print("-" * 70)
