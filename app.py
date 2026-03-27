"""
Build Your Own AI Agent - 21天课程 Flask后端
=============================================
21天AI Agent开发课程，包含3周内容：
- 第1周：Python基础 + API基础 + 第一个Agent
- 第2周：工具Agent、浏览器Agent、编码Agent...
- 第3周：生产部署、监控、安全、进阶模式

路由结构:
- GET  /                    : 首页 (21天课程概览)
- GET  /day/<n>             : 第N天内容页
- GET  /demo/<n>            : 第N天互动演示
- POST /api/chat/<n>        : 第N天的聊天API
- GET  /api/days            : 所有天数的元数据
- GET  /api/day/<n>         : 第N天的详细内容
- GET  /static/<path>       : 静态文件

运行方式:
    cd /root/.openclaw/workspace/build-your-own-ai-agent
    pip install -r requirements.txt
    python app.py
    访问: http://localhost:5001
"""

import os
import json
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS

# OpenAI SDK
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI SDK not installed. Demo mode active.")

# ============================================
# 配置
# ============================================

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', 'YOUR_API_KEY_HERE')

app = Flask(__name__,
            template_folder='.',
            static_folder='static')
CORS(app)

if OPENAI_AVAILABLE and OPENAI_API_KEY != 'YOUR_API_KEY_HERE':
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None
    print("Note: Running in demo mode. Set OPENAI_API_KEY for real responses.")

# ============================================
# 21天课程数据
# ============================================

DAYS = [
    # ============ 第1周：基础铺垫 ============
    {
        'id': 1,
        'slug': 'python-oop',
        'title': 'Python面向对象',
        'theme': 'Agent的数据结构基础',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '理解面向对象在AI Agent开发中的核心作用',
        'difficulty': 1,
        'status': 'ready',
        'description': '从零开始理解Python面向对象编程，学会用class定义Agent，掌握封装、继承、多态在AI代码中的应用。',
        'key_concepts': ['类与对象', '属性与方法', '继承与多态', 'Agent类设计模式'],
        'folder': 'DAYS/day-01-python-oop'
    },
    {
        'id': 2,
        'slug': 'http-api',
        'title': 'HTTP与API',
        'theme': 'Agent与外部世界通信',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '理解HTTP协议和RESTful API设计规范',
        'difficulty': 2,
        'status': 'ready',
        'description': '学习HTTP协议、RESTful API规范，用Python requests库调用外部API，为Agent调用工具打下基础。',
        'key_concepts': ['HTTP协议', 'RESTful API', 'GET/POST请求', 'JSON数据处理'],
        'folder': 'DAYS/day-02-http-api'
    },
    {
        'id': 3,
        'slug': 'json-data',
        'title': 'JSON与数据处理',
        'theme': 'Agent的思考语言',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '掌握JSON数据格式和Python数据处理技巧',
        'difficulty': 2,
        'status': 'ready',
        'description': '深入学习JSON结构、Python字典与列表操作、数据验证与转换。Agent通过JSON格式传递结构化数据。',
        'key_concepts': ['JSON结构', 'Python数据结构', '数据验证', '异常处理'],
        'folder': 'DAYS/day-03-json-data'
    },
    {
        'id': 4,
        'slug': 'qa-bot',
        'title': '第一个QA Bot',
        'theme': '用OpenAI API构建问答Agent',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '调用OpenAI API构建第一个智能问答Agent',
        'difficulty': 2,
        'status': 'ready',
        'description': '调用OpenAI GPT模型，构建一个可以对话的问答Bot。学会消息格式化、token计算、API响应解析。',
        'key_concepts': ['OpenAI API', 'Chat Completion', '消息角色', 'Temperature控制'],
        'folder': 'DAYS/day-04-qa-bot'
    },
    {
        'id': 5,
        'slug': 'flask-web',
        'title': 'Flask Web界面',
        'theme': '给Agent装上界面',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '学会用Flask构建Web界面，让Agent可交互',
        'difficulty': 3,
        'status': 'ready',
        'description': '用Flask构建Web服务器，设计API路由，渲染HTML模板，让问答Bot在浏览器中运行。',
        'key_concepts': ['Flask路由', '模板渲染', 'POST请求', '会话管理'],
        'folder': 'DAYS/day-05-flask-web'
    },
    {
        'id': 6,
        'slug': 'first-deployment',
        'title': '第一次部署',
        'theme': '让Agent上线服务',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '将Flask应用部署到Railway/Render平台',
        'difficulty': 3,
        'status': 'ready',
        'description': '学习Railway/Render平台部署流程，配置环境变量，让你的Agent可以被任何人访问。',
        'key_concepts': ['Railway部署', '环境变量', '域名配置', '日志查看'],
        'folder': 'DAYS/day-06-first-deployment'
    },
    {
        'id': 7,
        'slug': 'deployment-deep',
        'title': '部署深入：日志与监控',
        'theme': '让Agent稳定运行',
        'week': 1,
        'week_name': '第一周：基础铺垫',
        'goal': '学会日志记录、性能监控、域名绑定',
        'difficulty': 3,
        'status': 'ready',
        'description': '搭建生产级日志系统，配置Sentry监控，绑定自定义域名，让Agent 7x24稳定运行。',
        'key_concepts': ['日志系统', 'Sentry监控', 'Nginx反向代理', 'HTTPS配置'],
        'folder': 'DAYS/day-07-deployment-deep',

    },
    # ============ 第2周：Agent核心能力 ============
    {
        'id': 8,
        'slug': 'tool-agent',
        'title': '工具Agent',
        'theme': '给Agent装上手',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '实现ReAct模式，让Agent调用外部工具',
        'difficulty': 4,
        'status': 'ready',
        'description': '实现ReAct（Reasoning + Acting）模式，让Agent能够使用计算器、搜索、代码执行等工具。',
        'key_concepts': ['ReAct模式', '工具定义', '函数调用', '结果解析'],
        'folder': 'DAYS/day-08-tool-agent'
    },
    {
        'id': 9,
        'slug': 'browser-agent',
        'title': '浏览器Agent',
        'theme': '让Agent浏览网页',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '构建能自动浏览网页的Agent',
        'difficulty': 4,
        'status': 'ready',
        'description': '用Playwright/Selenium实现浏览器自动化，让Agent能够搜索网页、提取信息、点击按钮。',
        'key_concepts': ['Playwright', '网页解析', 'BeautifulSoup', '自动导航'],
        'folder': 'DAYS/day-09-browser-agent'
    },
    {
        'id': 10,
        'slug': 'coding-agent',
        'title': '编码Agent',
        'theme': '会写代码的AI',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '让Agent生成并执行Python代码',
        'difficulty': 4,
        'status': 'ready',
        'description': '构建能生成、测试、调试代码的Agent。使用代码沙箱执行LLM生成的Python代码。',
        'key_concepts': ['代码生成', '沙箱执行', '错误处理', 'REPL循环'],
        'folder': 'DAYS/day-10-coding-agent'
    },
    {
        'id': 11,
        'slug': 'research-agent',
        'title': '研究Agent',
        'theme': '自动搜索与总结',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '构建能自动搜索、多源总结的研究助手',
        'difficulty': 3,
        'status': 'ready',
        'description': '结合搜索API和LLM摘要能力，构建自动化研究助手，从多个来源收集并综合信息。',
        'key_concepts': ['多源搜索', '内容摘要', '引用格式化', '研究报告生成'],
        'folder': 'DAYS/day-11-research-agent'
    },
    {
        'id': 12,
        'slug': 'multimodal-agent',
        'title': '多模态Agent',
        'theme': '看图听歌的AI',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '让Agent能处理图像和音频',
        'difficulty': 4,
        'status': 'ready',
        'description': '集成GPT-4V视觉能力和Whisper语音识别，构建能理解图片和音频的多模态Agent。',
        'key_concepts': ['GPT-4V', 'Whisper', '图像理解', '跨模态推理'],
        'folder': 'DAYS/day-12-multimodal-agent'
    },
    {
        'id': 13,
        'slug': 'memory-agent',
        'title': '记忆Agent',
        'theme': '长期记忆的实现',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '实现Agent的长期记忆系统',
        'difficulty': 4,
        'status': 'ready',
        'description': '使用向量数据库（Chroma）实现语义记忆，让Agent跨会话记住用户偏好和对话历史。',
        'key_concepts': ['向量嵌入', 'Chroma数据库', '语义搜索', '记忆检索'],
        'folder': 'DAYS/day-13-memory-agent'
    },
    {
        'id': 14,
        'slug': 'workflow-agent',
        'title': '工作流Agent',
        'theme': '编排复杂任务',
        'week': 2,
        'week_name': '第二周：Agent核心能力',
        'goal': '实现多步骤、可条件分支的工作流编排',
        'difficulty': 5,
        'status': 'ready',
        'description': '用状态机模式实现复杂工作流，支持条件分支、错误恢复、任务并行。',
        'key_concepts': ['状态机', '任务编排', '条件分支', '错误恢复'],
        'folder': 'DAYS/day-14-workflow-agent'
    },
    # ============ 第3周：生产级部署 ============
    {
        'id': 15,
        'slug': 'conversational-agent',
        'title': '对话Agent',
        'theme': '有灵魂的对话',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '构建有上下文感知和人格的对话Agent',
        'difficulty': 3,
        'status': 'ready',
        'description': '设计对话流程、上下文管理、人格设定，构建有吸引力的对话体验。',
        'key_concepts': ['对话设计', '上下文管理', '人格与语气', '对话流程'],
        'folder': 'DAYS/day-15-conversational-agent'
    },
    {
        'id': 16,
        'slug': 'autonomous-agent',
        'title': '自主Agent',
        'theme': '自动驾驶的AI',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '实现完全自主决策的Agent',
        'difficulty': 5,
        'status': 'ready',
        'description': '实现Goal→Plan→Act→Observe的自主循环，Agent可以自主设定子目标并执行。',
        'key_concepts': ['自主决策', '目标分解', 'OODA循环', '安全护栏'],
        'folder': 'DAYS/day-16-autonomous-agent'
    },
    {
        'id': 17,
        'slug': 'advanced-patterns',
        'title': '进阶模式',
        'theme': 'Chain、Tree、Graph',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '掌握Agent架构的进阶模式',
        'difficulty': 5,
        'status': 'ready',
        'description': '深入LLMAgent的架构模式：Chain-of-Thought、Tree-of-Thought、Graph-of-Thought。',
        'key_concepts': ['CoT思维链', 'ToT思维树', 'GoG思维图', '架构模式'],
        'folder': 'DAYS/day-17-advanced-patterns'
    },
    {
        'id': 18,
        'slug': 'production-deployment',
        'title': '生产部署',
        'theme': 'Docker与Kubernetes',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '用Docker和Kubernetes部署Agent服务',
        'difficulty': 5,
        'status': 'ready',
        'description': 'Docker容器化Agent服务，编写Dockerfile和docker-compose，Kubernetes集群部署。',
        'key_concepts': ['Docker', 'Kubernetes', '服务容器化', '集群管理'],
        'folder': 'DAYS/day-18-production-deployment'
    },
    {
        'id': 19,
        'slug': 'monitoring',
        'title': '监控与可观测性',
        'theme': '让Agent可测量',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '构建完整的监控和可观测性体系',
        'difficulty': 4,
        'status': 'ready',
        'description': '搭建Prometheus + Grafana监控面板，结构化日志收集，链路追踪（Jaeger）。',
        'key_concepts': ['Prometheus', 'Grafana', '结构化日志', '链路追踪'],
        'folder': 'DAYS/day-19-monitoring'
    },
    {
        'id': 20,
        'slug': 'security',
        'title': '安全与合规',
        'theme': '保护Agent与用户',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '实现Agent的安全防护和合规检查',
        'difficulty': 4,
        'status': 'ready',
        'description': '实现输入过滤、输出审核、权限控制、审计日志。保护Agent不被恶意prompt注入攻击。',
        'key_concepts': ['Prompt注入', '输入过滤', '权限控制', '审计日志'],
        'folder': 'DAYS/day-20-security'
    },
    {
        'id': 21,
        'slug': 'capstone',
        'title': '毕业项目',
        'theme': '构建你的终极Agent',
        'week': 3,
        'week_name': '第三周：生产级部署',
        'goal': '综合所有技能，构建并部署一个完整的Agent产品',
        'difficulty': 5,
        'status': 'ready',
        'description': '综合21天所学，从需求分析到架构设计，从编码实现到生产部署，完成一个完整的Agent项目。',
        'key_concepts': ['需求分析', '架构设计', '编码实现', '生产部署'],
        'folder': 'DAYS/day-21-capstone'
    },
]

# 按周分组
WEEKS = {
    1: {'name': '第一周：基础铺垫', 'description': 'Python基础、API调用、Web开发、第一次部署', 'days': []},
    2: {'name': '第二周：Agent核心能力', 'description': '工具Agent、浏览器Agent、编码Agent、记忆Agent', 'days': []},
    3: {'name': '第三周：生产级部署', 'description': '对话Agent、自主Agent、Docker部署、监控安全', 'days': []},
}
for day in DAYS:
    WEEKS[day['week']]['days'].append(day)


# ============================================
# 路由：页面
# ============================================

@app.route('/')
def index():
    """首页：21天课程概览"""
    return render_template('index.html', days=DAYS, weeks=WEEKS)


@app.route('/day/<int:day_id>')
def day_page(day_id):
    """第N天内容页"""
    day_data = next((d for d in DAYS if d['id'] == day_id), None)
    if not day_data:
        return f"Day {day_id} not found", 404

    # 加载当天代码
    folder = day_data['folder']
    code_content = ""
    code_path = os.path.join(folder, 'code.py')
    try:
        with open(code_path, 'r', encoding='utf-8') as f:
            code_content = f.read()
    except FileNotFoundError:
        code_content = f"# 代码文件未找到: {code_path}"

    # 加载README
    readme_content = ""
    readme_path = os.path.join(folder, 'README.md')
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme_content = f.read()
    except FileNotFoundError:
        readme_content = f"# 内容待补充: {readme_path}"

    # 导航：上一天/下一天
    prev_day = next((d for d in DAYS if d['id'] == day_id - 1), None)
    next_day = next((d for d in DAYS if d['id'] == day_id + 1), None)

    return render_template(
        'day.html',
        day=day_data,
        days=DAYS,
        weeks=WEEKS,
        code_content=code_content,
        readme_content=readme_content,
        prev_day=prev_day,
        next_day=next_day
    )


@app.route('/demo/<int:demo_id>')
def demo(demo_id):
    """第N天的互动演示页"""
    day_data = next((d for d in DAYS if d['id'] == demo_id), None)
    if not day_data:
        return f"Demo {demo_id} not found", 404

    demo_html_path = os.path.join(day_data['folder'], 'demo.html')
    try:
        with open(demo_html_path, 'r', encoding='utf-8') as f:
            demo_html = f.read()
    except FileNotFoundError:
        demo_html = """
        <div style="text-align:center;padding:3rem;color:var(--text-secondary);">
            <h2>🚧 演示页面待补充</h2>
            <p>Day %d 的互动演示正在开发中...</p>
        </div>
        """ % demo_id

    return render_template(
        'demo_page.html',
        day=day_data,
        demo_html=demo_html
    )


# ============================================
# 路由：API
# ============================================

@app.route('/api/days')
def get_days():
    """获取所有21天的元数据"""
    return jsonify({
        'total': len(DAYS),
        'weeks': WEEKS,
        'days': [{k: v for k, v in d.items() if k != 'folder'} for d in DAYS]
    })


@app.route('/api/day/<int:day_id>')
def get_day(day_id):
    """获取第N天的详细内容"""
    day_data = next((d for d in DAYS if d['id'] == day_id), None)
    if not day_data:
        return jsonify({'error': f'Day {day_id} not found'}), 404

    folder = day_data['folder']
    code_content = ""
    code_path = os.path.join(folder, 'code.py')
    try:
        with open(code_path, 'r', encoding='utf-8') as f:
            code_content = f.read()
    except FileNotFoundError:
        pass

    return jsonify({
        **day_data,
        'code_content': code_content
    })


@app.route('/api/chat/<int:day_id>', methods=['POST'])
def chat(day_id):
    """第N天的聊天API（demo模式，无需API key）"""
    data = request.get_json()
    message = data.get('message', '')

    if not message:
        return jsonify({'response': None, 'error': 'No message provided'})

    if not client:
        return jsonify({
            'response': get_demo_response(day_id, message),
            'error': None
        })

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": get_system_prompt(day_id)},
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({
            'response': response.choices[0].message.content,
            'error': None
        })
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


def get_system_prompt(day_id):
    """根据Day返回对应的system prompt"""
    prompts = {
        1: "你是一位Python面向对象编程专家，用简洁有趣的方式解释类、对象、继承等概念。",
        2: "你是一位Web技术专家，精通HTTP协议和RESTful API设计。",
        3: "你是一位数据处理专家，擅长JSON和数据结构。",
        4: "你是一位AI助手，用OpenAI API构建的问答机器人。",
        5: "你是一位全栈工程师，擅长Flask Web开发。",
        6: "你是一位DevOps工程师，精通云端部署。",
        7: "你是一位SRE专家，精通日志和监控。",
        8: "你是一位Agent开发专家，精通ReAct模式和工具调用。",
    }
    return prompts.get(day_id, "你是一位AI Agent开发专家。请简洁友好地回答用户的问题。")


def get_demo_response(day_id, message):
    """Demo模式下的预设回复"""
    msg_lower = message.lower()

    demos = {
        1: {
            'intro': "🐍 我是Python OOP问答助手！",
            'class': "类（Class）是面向对象的核心——它是对一类事物的抽象描述。比如`class Dog`描述所有狗的特征。",
            'inherit': "继承让子类获得父类的属性和方法，比如`class GuideDog(Dog)`继承Dog并添加导航能力。",
            'agent': "在AI Agent中，每个Agent就是一个class实例，有自己的状态（memory）、能力（tools）和行为（act）！",
        },
        4: {
            'intro': "🤖 QA Bot demo模式 — 设置OPENAI_API_KEY获得真实回复",
            'agent': "AI Agent是一个能感知环境、做出决策、执行动作的系统。它不只是回答问题，而是真正做事。",
            'api': "OpenAI Chat API发送消息列表，返回助手的回复。核心是next-token prediction（下一个token预测）。",
        },
        8: {
            'intro': "🔧 工具Agent demo — 调用工具而非只是说话",
            'react': "ReAct = Reasoning + Acting。Agent先思考，再用工具行动，观察结果后继续循环。",
            'tool': "工具需要定义schema：name（工具名）、description（用途）、parameters（参数）。",
        },
    }

    day_demo = demos.get(day_id, {})
    for key, val in day_demo.items():
        if key in msg_lower or any(k in msg_lower for k in ['what', 'how', 'why']):
            return val

    if 'hello' in msg_lower or 'hi' in msg_lower:
        return day_demo.get('intro', f"你好！我是Day {day_id}的Demo助手。有什么可以帮你？")

    return f"[Day {day_id} Demo] 收到: {message}。这是demo模式的回复。设置OPENAI_API_KEY环境变量可获得真实AI能力。"


# ============================================
# 路由：静态文件
# ============================================

@app.route('/static/<path:filename>')
def serve_static(filename):
    """静态文件服务"""
    return send_from_directory('static', filename)


@app.route('/DAYS/<path:filename>')
def serve_day_file(filename):
    """Days目录下的文件访问"""
    return send_from_directory('DAYS', filename)


# ============================================
# 错误处理
# ============================================

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html', days=DAYS, weeks=WEEKS), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


# ============================================
# 启动入口
# ============================================

if __name__ == '__main__':
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🤖 Build Your Own AI Agent - 21天课程                       ║
║                                                               ║
║   🌐 服务器运行: http://localhost:5001                        ║
║   📅 课程周期: 3周 (第1周→第2周→第3周)                         ║
║                                                               ║
║   Ctrl+C 停止服务器                                           ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    app.run(host='0.0.0.0', port=5001, debug=True)
