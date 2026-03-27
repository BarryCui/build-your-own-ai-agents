# 🤖 AI Agent开发者21天修炼

<p align="center">

[![GitHub Stars](https://img.shields.io/github/stars/your-repo/build-your-own-ai-agent?style=for-the-badge&logo=github&color=00d4ff)](https://github.com/your-repo/build-your-own-ai-agent)
[![GitHub Forks](https://img.shields.io/github/forks/your-repo/build-your-own-ai-agent?style=for-the-badge&logo=github&color=a855f7)](https://github.com/your-repo/build-your-own-ai-agent)
[![License](https://img.shields.io/github/license/your-repo/build-your-own-ai-agent?style=for-the-badge&color=22c55e)](https://github.com/your-repo/build-your-own-ai-agent)
[![Python](https://img.shields.io/badge/Python-3.8+-yellow?style=for-the-badge&logo=python)](https://www.python.org)

</p>

> **21天，从Python新手到能部署生产级AI Agent的开发者。**
>
> 从第一天就写代码，从第一天就部署到线上。
> 不是"学完再做"，是边学边部署，21天后手里有一个真正跑在服务器上的AI Agent。

---

## 🎯 一句话介绍

本课程的目标：**21天后，你是一个能独立开发并部署生产级AI Agent的工程师。**

- ✅ 不是Prompt提示词课程，而是真正的Agent开发课
- ✅ 不是"看完视频就忘"，而是每天手把手写代码
- ✅ 不是"知识点罗列"，而是21天循序渐进的学习路径
- ✅ 不是"学完再部署"，而是Day 1就部署到线上

---

## 🗺️ 课程路线图

| 阶段 | 时间 | 主题 | 核心能力 |
|:----:|------|------|----------|
| **第一周** | Day 1-7 | 🌱 基础与感知 | 搭建开发环境，理解API，设计Prompt，Tool Calling，Day 1就用Docker部署 |
| **第二周** | Day 8-14 | ⚙️ 记忆与推理 | 对话上下文管理，向量数据库，ReAct推理，多步骤编排，Guardrails安全 |
| **第三周** | Day 15-21 | 🏔️ 生产与自主 | 多模态Agent，自主决策，多Agent协作，性能优化，生产级部署，5选1毕业项目 |

---

## 📅 每日学习目标

### 第一周：基础与感知

| Day | 主题 | 今日目标 | 代码量 |
|:--:|------|----------|:------:|
| **Day 1** | 搭建开发环境 | 跑通第一个AI Agent并部署到本地Docker | ~50行 |
| **Day 2** | OpenAI API深入 | 理解messages格式、流式输出、Token计算 | ~80行 |
| **Day 3** | Prompt工程 | 设计系统提示词、Few-shot、思维链 | ~60行 |
| **Day 4** | Flask Web服务 | 把Agent封装成REST API接口 | ~100行 |
| **Day 5** | Tool Calling | 给Agent装上计算器、搜索、代码执行能力 | ~120行 |
| **Day 6** | Docker容器化 | 写Dockerfile，docker-compose本地部署 | ~20行 |
| **Day 7** | Week 1实战 | 把问答Agent部署到线上（Railway/Render） | ~50行 |

### 第二周：记忆与推理

| Day | 主题 | 今日目标 | 代码量 |
|:--:|------|----------|:------:|
| **Day 8** | 对话上下文 | 管理多轮对话历史，防止上下文溢出 | ~80行 |
| **Day 9** | 长期记忆 | 用ChromaDB实现向量检索记忆 | ~100行 |
| **Day 10** | ReAct推理 | 实现Think-Act-Observe推理循环 | ~130行 |
| **Day 11** | 工作流编排 | 多步骤任务分解与条件分支 | ~100行 |
| **Day 12** | 错误处理 | 重试机制、降级策略、超时控制 | ~80行 |
| **Day 13** | 安全Guardrails | 输入过滤、输出审核、权限控制 | ~90行 |
| **Day 14** | Week 2实战 | 带记忆的客服Agent，支持知识库问答 | ~150行 |

### 第三周：生产与自主

| Day | 主题 | 今日目标 | 代码量 |
|:--:|------|----------|:------:|
| **Day 15** | 多模态Agent | 让Agent能看懂图片、听懂语音 | ~100行 |
| **Day 16** | 自主决策 | 目标分解、任务规划、自我评估 | ~120行 |
| **Day 17** | 多Agent协作 | 规划Agent+执行Agent+审核Agent协作 | ~150行 |
| **Day 18** | 性能与成本 | Token优化、缓存策略、成本监控 | ~80行 |
| **Day 19** | 生产级部署 | 监控日志、Health Check、滚动更新 | ~100行 |
| **Day 20** | 最终项目 | 选择5个毕业项目之一开始开发 | — |
| **Day 21** | 毕业答辩 | 项目部署上线，代码Code Review | — |

---

## 🏗️ 项目结构

```
build-your-own-ai-agent/
├── README.md                    # 你在这里
├── index.html                   # 落地页（含21天路线图展示）
├── app.py                       # Flask主服务
├── requirements.txt             # Python依赖
├── starter/                     # 🚀 START HERE — Day 1从这里开始
│   ├── main.py                  # 最简Agent，50行代码
│   └── requirements.txt         # 仅openai
├── DAYS/                        # 21天课程代码
│   ├── day-01/                  # 搭建环境 + 第一个Agent
│   ├── day-02/                  # OpenAI API深入
│   ├── day-03/                  # Prompt工程
│   ├── day-04/                  # Flask Web服务
│   ├── day-05/                  # Tool Calling
│   ├── day-06/                  # Docker容器化
│   ├── day-07/                  # Week1实战
│   ├── day-08/                  # 对话上下文
│   ├── day-09/                  # 长期记忆(ChromaDB)
│   ├── day-10/                  # ReAct推理
│   ├── day-11/                  # 工作流编排
│   ├── day-12/                  # 错误处理
│   ├── day-13/                  # 安全Guardrails
│   ├── day-14/                  # Week2实战
│   ├── day-15/                  # 多模态Agent
│   ├── day-16/                  # 自主决策
│   ├── day-17/                  # 多Agent协作
│   ├── day-18/                  # 性能优化
│   ├── day-19/                  # 生产级部署
│   ├── day-20/                  # 最终项目启动
│   └── day-21/                  # 毕业答辩
├── PROJECTS/                    # 5个最终项目模板
│   ├── 01-smart客服/            # 项目一：智能客服机器人
│   ├── 02-research助手/          # 项目二：自动化研究助手
│   ├── 03-code-review/           # 项目三：代码审查Agent
│   ├── 04-personal管家/          # 项目四：个人日程管家
│   └── 05-multi-agent/           # 项目五：多Agent协作系统
├── docs/
│   ├── CONTRIBUTING.md           # 贡献指南
│   └── DEPLOY.md                 # 部署文档
└── static/
    ├── css/style.css
    └── js/main.js
```

---

## 🚀 如何开始

### 环境要求

- Python 3.8+
- Docker（Day 6开始需要）
- OpenAI API Key（[platform.openai.com/api-keys](https://platform.openai.com/api-keys)获取）

### 安装步骤

```bash
# 1. 克隆代码
git clone https://github.com/your-repo/build-your-own-ai-agent.git
cd build-your-own-ai-agent

# 2. 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置API Key
export OPENAI_API_KEY=sk-your-key-here  # Linux/macOS
# set OPENAI_API_KEY=sk-your-key-here   # Windows

# 5. 启动Day 1
python app.py
```

然后打开 **http://localhost:5001** 开始你的Day 1！

### 不需要API Key也能看代码

所有代码都附有详细注释，即使没有API Key也能学习代码逻辑。

---

## 🎓 5个最终项目选项

完成21天修炼后，从中选择一个作为毕业项目：

| # | 项目名称 | 简介 | 技术亮点 |
|:-:|---------|------|----------|
| 01 | **智能客服机器人** | 7×24在线，多轮对话，知识库检索，情感分析 | Flask API + ChromaDB + 知识库 |
| 02 | **自动化研究助手** | 自动搜索论文，提取摘要，生成结构化报告 | 爬虫 + 多源聚合 + 定时任务 |
| 03 | **代码审查Agent** | 自动分析GitHub PR，识别Bug，给出优化建议 | GitHub API + AST分析 + CI/CD |
| 04 | **个人日程管家** | 自然语言日程管理，日历集成，长期记忆 | NLU + 日历API + 记忆系统 |
| 05 | **多Agent协作系统** | 规划Agent + 执行Agent + 审核Agent协作 | Multi-Agent + 工作流编排 |

---

## 🔥 这门课的特殊之处

| 对比项 | 其他教程 | 本课程 |
|--------|----------|--------|
| **起点** | 第一周讲概念 | Day 1就跑通Agent |
| **部署** | 学完再部署 | Day 1就用Docker |
| **学习方式** | 知识点罗列 | 每天一个具体目标 |
| **代码质量** | Demo代码 | 生产级工程实践 |
| **安全性** | 不讲安全 | Guardrails Day 1就讲 |
| **学习路径** | 随机的 | 21天循序渐进 |

---

## 🤝 贡献指南

欢迎各种形式的贡献！请参阅 [CONTRIBUTING.md](./docs/CONTRIBUTING.md) 了解详情。

**我们欢迎：**

- 🐛 Bug修复
- 📚 新增Day内容或练习
- 📖 文档改进
- 🌐 翻译（欢迎中英文）
- 💡 新增最终项目模板
- 🧪 增加测试用例

**贡献步骤：**

```bash
# 1. Fork本仓库
# 2. 创建特性分支
git checkout -b feature/amazing-feature

# 3. 提交改动
git commit -m 'Add some amazing feature'

# 4. 推送到分支
git push origin feature/amazing-feature

# 5. 创建Pull Request
```

---

## 📜 License

本项目基于 [MIT License](./LICENSE) 开源，你可以自由使用、修改和分发。

---

<p align="center">

**⭐ 如果这门课对你有帮助，请在GitHub上Star！**

**它能帮助更多开发者找到我们，也鼓励我们持续更新。**

用❤️为开发者打造 · MIT License · 开放源代码

</p>

<pre style="background: #0a0a0f; padding: 15px; border-radius: 8px; text-align: center; color: #64748b;">
"21天后，你会感谢今天做出决定的自己。"
—— 每一个完成21天修炼的开发者
</pre>
