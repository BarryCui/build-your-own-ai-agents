# QA验收标准 — AI Agent开发者21天修炼

## 上线标准（必须全部满足）

### 1. 代码可用性
- [ ] `python3 code.py` 能直接运行（无语法错误、无缺失依赖报错）
- [ ] 所有chapter的code.py都有对应的demo.html可运行
- [ ] Flask server启动后，首页和所有demo路由返回HTTP 200
- [ ] API endpoints返回正确格式的JSON
- [ ] 代码在demo mode（无API key）下能跑通核心流程

### 2. 教程与代码对应
- [ ] 每个code.py文件有完整的中文注释（THEORY/WHY/KEY INSIGHT标记）
- [ ] README.md的每个代码示例能在code.py中找到对应实现
- [ ] 章节标题、顺序、命名与CURRICULUM.md一致
- [ ] 没有"章节目录"但实际内容对不上的情况

### 3. 教程通俗易懂、引导性好
- [ ] 每章README.md有"今日目标"（用一句话说清楚这章做什么）
- [ ] 每章README.md有"验收标准"（用 checklist 让人知道自己做对了）
- [ ] 每章README.md有"常见坑"（至少3条真实有效的避坑指南）
- [ ] 代码注释不只是说"做什么"，更重要的是说"为什么这样做"
- [ ] 文档能讓一个只懂Python基本语法的人上手

### 4. 项目有实际意义，不是玩具
- [ ] 最终项目（Week 3）必须是真实可用的应用，不是"Hello World"
- [ ] 每个agent类型都有真实的use case说明（谁会用？为什么用？）
- [ ] 部署内容必须是真实云端部署流程（不是"按个按钮就完成了"）
- [ ] 代码里没有`pass`作为占位符，所有函数都有真实实现

### 5. 开源项目质量
- [ ] README.md有清晰的安装步骤（`pip install -r requirements.txt` → `python app.py` → 打开浏览器）
- [ ] 有CONTRIBUTING.md（哪怕是简单的）
- [ ] 有LICENSE（MIT）
- [ ] 代码风格一致（注释风格、命名规范、文件结构）
- [ ] 没有硬编码的敏感信息（API key等必须用环境变量）
- [ ] 所有外部资源（CDN链接等）可访问
- [ ] GitHub badge链接格式正确（即使还没创建repo，预填格式要对）

---

## 质量分级

| 等级 | 描述 |
|------|------|
| 🟢 **合格** | 满足以上全部标准 |
| 🟡 **返工** | 满足大部分，但有明显缺陷（见具体问题列表） |
| 🔴 **不合格** | 核心功能不可用，或教程完全不对应代码 |

---

## 每日检查清单（每个Chapter交付时检查）

```
Chapter N 检查单：
□ README.md ≥ 500行
□ README.md 包含：今日目标、核心概念、代码详解、验收标准、常见坑
□ code.py ≥ 100行（真实代码，不是占位）
□ code.py 无 `pass` 占位符
□ demo.html 存在且可运行
□ 运行 `python3 code.py` 无报错（可以是demo mode）
□ Flask路由 /chapter/N 和 /demo/N 都返回 HTTP 200
□ 章节之间无重复内容（每个chapter有独特价值）
□ 用中文写注释和文档
```

---

## 迭代流程

1. 开发agent完成一个组件
2. 我（QA）检查：对照上述标准逐项核对
3. 如有不合格项 → 在组件的issue里列出具体问题和修改要求，发回开发agent返工
4. 重复直到合格
5. 全部合格后，合并进main分支

---

## 当前项目状态

- SPEC.md: ✅ 完成
- CURRICULUM.md: ✅ 完成
- 落地页/landing page: 🟡 待重建（需按新21天故事重写）
- README.md: 🟡 待重建（需换成课程路线图）
- Week 1 content (Day 1-7): 🔴 未开始
- Week 2 content (Day 8-14): 🔴 未开始
- Week 3 content (Day 15-21): 🔴 未开始
- Flask demo server: 🟡 需更新（路由需要对应21天）
- Deployment configs: 🔴 未开始
