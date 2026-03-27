# Day 16: 项目开发 — 核心功能实现

## 🎯 今日目标

今天是项目开发的第一天！你将基于昨天选择的项目，开始实现核心功能。

**今日任务：**
1. 明确项目的核心模块架构
2. 搭建项目代码骨架
3. 实现第一个核心功能模块
4. 学会使用 TDD（测试驱动开发）
5. 掌握 Git 版本控制最佳实践

---

## 🔧 核心架构设计

根据昨天选择的项目的不同，核心架构也有所不同。让我为每个项目类型详细说明。

### 📁 统一的项目目录结构

无论选择哪个项目，推荐使用以下目录结构：

```
my-project/
├── src/                    # 源代码
│   ├── __init__.py
│   ├── main.py            # 主入口
│   ├── config.py          # 配置
│   ├── models/            # 数据模型
│   ├── services/         # 业务逻辑
│   ├── api/              # API层
│   └── utils/            # 工具函数
├── tests/                 # 测试代码
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_services.py
│   └── test_api.py
├── docs/                  # 文档
├── scripts/               # 脚本
├── requirements.txt       # 依赖
├── .env.example           # 环境变量示例
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

### 🏗️ 各项目的核心模块

#### 项目1: 智能客服机器人

```
src/
├── knowledge_base/        # 知识库模块
│   ├── document_loader.py
│   ├── text_splitter.py
│   ├── embeddings.py
│   └── vector_store.py
├── dialogue/             # 对话管理
│   ├── dialogue_manager.py
│   ├── context.py
│   └── memory.py
├── nlu/                   # 自然语言理解
│   ├── intent_recognition.py
│   └── sentiment_analyzer.py
├── rag/                   # RAG核心
│   ├── retriever.py
│   └── generator.py
└── api/
    └── chat_api.py
```

**核心类图：**
```
UserInput
    ↓
NLU模块 (意图识别 + 情感分析)
    ↓
DialogueManager (上下文管理)
    ↓
RAG检索 (知识库 → 相关文档)
    ↓
LLM生成 (组合上下文 + 知识)
    ↓
Response + 情感适配
```

#### 项目2: 自动化研究助手

```
src/
├── search/               # 搜索模块
│   ├── google_searcher.py
│   ├── arxiv_searcher.py
│   └── multi_searcher.py
├── scraper/              # 内容抓取
│   ├── web_scraper.py
│   └── content_parser.py
├── summarizer/           # 摘要生成
│   ├── text_summarizer.py
│   └── key_facts_extractor.py
├── report/               # 报告生成
│   ├── report_generator.py
│   └── template_manager.py
└── api/
    └── research_api.py
```

#### 项目3: 代码审查Agent

```
src/
├── github/               # GitHub集成
│   ├── client.py
│   ├── pr_parser.py
│   └── diff_analyzer.py
├── analyzer/             # 代码分析
│   ├── bug_detector.py
│   ├── ast_analyzer.py
│   ├── security_checker.py
│   └── quality_metrics.py
├── reviewer/             # 审查逻辑
│   ├── code_reviewer.py
│   └── suggestion_generator.py
└── api/
    └── review_api.py
```

#### 项目4: 个人日程管家

```
src/
├── nlu/                   # 自然语言理解
│   ├── intent_parser.py
│   ├── entity_extractor.py
│   └── time_parser.py
├── calendar/             # 日历集成
│   ├── calendar_client.py
│   ├── event_manager.py
│   └── conflict_detector.py
├── memory/                # 记忆系统
│   ├── long_term_memory.py
│   ├── preference_learner.py
│   └── episodic_memory.py
├── scheduler/             # 日程调度
│   ├── schedule_manager.py
│   └── reminder_service.py
└── api/
    └── schedule_api.py
```

#### 项目5: 多Agent协作系统

```
src/
├── agents/               # Agent定义
│   ├── base/
│   │   ├── base_agent.py
│   │   └── agent_protocol.py
│   ├── planner/
│   │   └── planner_agent.py
│   ├── executor/
│   │   └── executor_agent.py
│   └── reviewer/
│       └── reviewer_agent.py
├── orchestrator/         # 协调器
│   ├── workflow_engine.py
│   ├── task_scheduler.py
│   └── communication_bus.py
├── tools/                # 工具注册
│   ├── search_tool.py
│   ├── code_tool.py
│   └── write_tool.py
└── api/
    └── agent_api.py
```

---

## 💻 模块拆分和开发顺序

### 🎯 开发顺序原则

**1. 先核心，后周边**
- 先实现核心业务逻辑
- 再添加 API 层、UI 层

**2. 先数据，后逻辑**
- 先定义数据模型
- 再实现业务逻辑

**3. 先接口，后实现**
- 先定义好模块间的接口
- 再逐个实现

**4. 先测试，后编码**
- 先写测试用例
- 再实现功能（TDD）

### 📋 各项目的开发顺序

#### 项目1（智能客服）的开发顺序：

```
第1步: 数据模型层
- 定义 Message, Conversation, Document 数据结构

第2步: 知识库模块
- 实现文档加载、分块
- 实现向量化和存储

第3步: 对话管理
- 实现对话上下文管理
- 实现多轮对话记忆

第4步: RAG检索
- 实现语义检索
- 实现上下文组装

第5步: LLM调用
- 实现 OpenAI API 调用
- 实现答案生成

第6步: 情感分析
- 实现情感识别
- 实现情感适配回复

第7步: API层
- 实现 FastAPI 接口
- 实现 WebSocket 支持
```

---

## 🧪 测试驱动开发（TDD）简介

### 什么是 TDD？

TDD = Test-Driven Development（测试驱动开发）

**核心理念：** 先写测试，再写代码

**开发流程：**
```
1. Red（红）: 写一个失败的测试
2. Green（绿）: 写最少的代码让测试通过
3. Refactor（重构）: 优化代码，保持测试通过
```

### 为什么 TDD 很重要？

1. **提高代码质量**：强制思考边界情况
2. **防止回归**：新增功能不会破坏旧功能
3. **文档作用**：测试就是最好的文档
4. **增强信心**：敢重构，不怕出错

### TDD 示例

假设我们要实现一个计算器：

```python
# tests/test_calculator.py
import pytest
from src.calculator import Calculator

def test_add_two_numbers():
    """测试加法"""
    calc = Calculator()
    assert calc.add(2, 3) == 5

def test_add_negative_numbers():
    """测试负数加法"""
    calc = Calculator()
    assert calc.add(-1, -1) == -2

def test_add_zero():
    """测试加零"""
    calc = Calculator()
    assert calc.add(5, 0) == 5
```

```python
# src/calculator.py
class Calculator:
    """计算器（初版）"""
    
    def add(self, a, b):
        # 最简单的实现
        return a + b
```

### pytest 快速入门

```bash
# 安装 pytest
pip install pytest pytest-cov

# 运行所有测试
pytest

# 运行特定文件
pytest tests/test_calculator.py

# 显示详细输出
pytest -v

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

**pytest 常用断言：**
```python
assert x == y           # 相等
assert x != y           # 不等
assert x is None        # 是 None
assert x in list        # 在列表中
assert raises(Exception): # 抛出异常
```

### 为何 TDD 特别适合 Agent 开发？

1. **Agent 依赖外部 API**：Mock 可以避免真实 API 调用
2. **输出不确定**：用断言限制输出格式
3. **多步骤流程**：每个步骤都可以独立测试
4. **迭代快**：快速验证 Prompt 改动

---

## 🔄 版本控制最佳实践

### Git 工作流

推荐使用 **GitHub Flow**（简单，适合小团队）：

```
main (生产分支)
    ↑
    │ (merge)
    │
feature/xxx (功能分支)
    ↑
    │
commit → commit → commit
```

### Branch 命名规范

```
feature/add-sentiment-analysis     # 新功能
fix/login-timeout-bug              # Bug修复
refactor/improve-rag-retrieval     # 重构
docs/update-api-docs               # 文档
experiment/try-new-embedding       # 实验
```

### Commit Message 规范

使用 **Conventional Commits** 格式：

```
<type>(<scope>): <subject>

[body]

[footer]
```

**Type 类型：**
| Type | 说明 |
|------|------|
| feat | 新功能 |
| fix | Bug修复 |
| docs | 文档 |
| style | 格式（不影响代码） |
| refactor | 重构 |
| perf | 性能优化 |
| test | 测试 |
| chore | 构建/工具 |

**示例：**
```
feat(dialogue): 添加多轮对话记忆功能

- 实现 ConversationMemory 类
- 支持上下文窗口自动截断
- 优化内存占用

Closes #123
```

### Git 黄金法则

1. **Commit 原子性**：一个 commit 只做一件事
2. **Commit 频率**：每完成一个小功能就 commit
3. **Commit 信息**：清楚描述做了什么
4. **不要 commit 大文件**：使用 .gitignore
5. **不要 commit 密钥**：使用环境变量

### 常用 Git 命令

```bash
# 创建并切换分支
git checkout -b feature/new-feature

# 添加文件
git add src/file.py
git add .  # 添加所有

# 提交
git commit -m "feat(scope): description"

# 推送到远程
git push -u origin feature/new-feature

# 合并到 main
git checkout main
git merge feature/new-feature
git push

# 查看状态
git status
git log --oneline -10

# 撤销
git checkout -- file.py      # 撤销工作区修改
git reset HEAD file.py       # 撤销暂存
git revert <commit>          # 撤销某个提交
```

---

## 🐛 常见开发错误和 Debug 技巧

### 1. Python 常见错误

**ImportError: No module named 'xxx'**
```python
# 解决：安装缺失的包
pip install xxx

# 或检查 PYTHONPATH
import sys
print(sys.path)
```

**NameError: name 'xxx' is not defined**
```python
# 解决：检查变量是否定义
# 可能是拼写错误
# 或是作用域问题
```

**TypeError: unsupported operand type**
```python
# 解决：检查类型转换
int("123") + 456  # 正确
# "123" + 456     # 错误！
```

### 2. API 相关错误

**Rate Limit 错误**
```python
import time

def call_api_with_retry(api_func, max_retries=3):
    for i in range(max_retries):
        try:
            return api_func()
        except RateLimitError:
            wait_time = 2 ** i  # 指数退避
            time.sleep(wait_time)
    raise Exception("Max retries reached")
```

**Timeout 错误**
```python
import requests

# 设置超时
response = requests.get(url, timeout=30)

# 或使用 curl_cffi
from curl_cffi import requests
response = requests.get(url, timeout=30)
```

### 3. Async 代码错误

**Event Loop 问题**
```python
import asyncio

# 正确：在事件循环中运行
async def main():
    result = await async_function()

asyncio.run(main())

# 错误：在同步代码中直接调用
# result = asyncio.run(async_function())  # 错误！
```

### 4. Debug 技巧

**print 调试法**
```python
# 在关键位置打印变量
print(f"DEBUG: variable = {variable}")

# 使用 logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug(f"variable = {variable}")
```

**pdb 调试法**
```python
import pdb

def buggy_function():
    pdb.set_trace()  # 设置断点
    # ... 代码 ...
    # 在命令行输入 n(next), s(step), c(continue), p(variable)
```

**IDE 调试**：推荐使用 VSCode 的调试功能

### 5. Agent 开发特殊 Debug

**Prompt 调试**
```python
# 保存每次 Prompt 和 Response
import json
from datetime import datetime

def log_prompt(prompt, response):
    with open(f"logs/prompt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", "w") as f:
        json.dump({
            "prompt": prompt,
            "response": response,
            "timestamp": datetime.now().isoformat()
        }, f, ensure_ascii=False)
```

**RAG Debug**
```python
# 检查检索结果
results = vector_store.similarity_search(query, k=5)
for i, doc in enumerate(results):
    print(f"[{i}] Score: {doc.metadata.get('score', 'N/A')}")
    print(f"    Content: {doc.page_content[:100]}...")
```

---

## ✅ 验收标准

完成 Day 16 的标志是：

1. **项目骨架已搭建**：目录结构完整
2. **核心模块已实现**：至少完成第一个核心模块
3. **有测试代码**：至少写了 3 个测试用例
4. **Git 仓库已初始化**：至少 3 个 commit
5. **README 已更新**：包含项目说明

### 自检清单

```
□ 项目目录结构已创建
□ 核心数据模型已定义
□ 第一个核心模块已实现
□ 有对应的测试文件
□ Git 仓库已初始化
□ 至少 3 个 commit
□ requirements.txt 已添加依赖
□ .env.example 已创建
□ README.md 已更新
```

---

## 🚀 今日作业

1. **必做**：按照开发顺序，完成第一个核心模块
2. **必做**：编写至少 3 个测试用例
3. **必做**：使用规范 commit message 提交代码
4. **选做**：尝试使用 pdb 进行断点调试

---

## 📚 扩展阅读

- [TDD 入门指南](https://testdriven.io/blog/tdd-with-python/)
- [Conventional Commits 规范](https://www.conventionalcommits.org/)
- [GitHub Flow 介绍](https://guides.github.com/introduction/flow/)
- [pytest 文档](https://docs.pytest.org/)

---

**Day 16 完成！** 
明天我们将学习如何把各个模块整合起来。💪

---

*课程进度：████████████████████████████░░░░░░░ 76% (16/21)*
