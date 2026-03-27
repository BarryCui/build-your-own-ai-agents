# 🖱️ Day 13: Browser Agent深化 — 自动化网页操作

---

## 🎯 今日目标

Day 12我们学习了如何"读取"网页，今天我们要学习如何"操作"网页——点击按钮、填写表单、滚动页面、等待元素出现。一个真正的Browser Agent应该能够像人类一样与网页交互：

1. **等待元素** — 等待页面加载完成，或等待某个元素出现
2. **点击交互** — 点击按钮、链接、复选框
3. **填写表单** — 输入文本、选择下拉菜单、上传文件
4. **滚动页面** — 处理长页面、懒加载、无限滚动
5. **处理弹窗** — 关闭对话框、接受/拒绝提示框

---

## 💡 理论讲解

### 🖱️ 为什么需要自动化操作？

Day 12的`requests + BeautifulSoup`只能处理**静态页面**。但现代网页越来越复杂：

**它们的问题**：
```
静态页面（requests可以处理）：
  HTML → 服务器直接返回完整HTML → 立即解析

动态页面（requests无法处理）：
  HTML框架 → JavaScript执行 → AJAX请求 → 数据渲染
  用户点击 → JavaScript响应 → DOM更新
```

**需要自动化的场景**：
- 单页应用（SPA）：Gmail、Twitter、Facebook
- 无限滚动：社交媒体信息流
- 登录墙后的内容：需要先登录才能访问
- 复杂的用户交互：多步骤表单、分步向导
- 验证码后的操作：需要人工或打码服务

### 🤖 Playwright vs Selenium

| 特性 | Playwright | Selenium |
|------|------------|----------|
| 性能 | ⭐⭐⭐⭐⭐ 更快 | ⭐⭐⭐ 中等 |
| API设计 | ⭐⭐⭐⭐⭐ 更现代简洁 | ⭐⭐⭐ 较老 |
| 浏览器支持 | Chrome, Firefox, Safari, Edge | Chrome, Firefox, Safari, Edge, IE |
| 移动端 | 支持 | 支持 |
| 社区 | ⭐⭐⭐⭐ 快速增长 | ⭐⭐⭐⭐⭐ 成熟庞大 |
| 录制功能 | 有 | 有 |
| 官方推荐 | ✅ 微软官方 | ✅ Selenium官方 |

**为什么选Playwright？**
1. **更现代**：由微软开发，API设计更符合现代编程习惯
2. **更稳定**：内置自动等待，不容易因为时序问题失败
3. **更快速**：执行速度比Selenium快 30-50%
4. **更可靠**：自动处理iframe、弹窗、文件下载等边缘情况

---

## 💻 Playwright基础

### 安装

```bash
pip install playwright
playwright install  # 安装浏览器驱动（首次运行需要）
```

### 核心概念

```python
from playwright.sync_api import sync_playwright

# 1. 启动浏览器
with sync_playwright() as p:
    browser = p.chromium.launch()  # 或 .firefox, .webkit
    
    # 2. 创建页面
    page = browser.new_page()
    
    # 3. 访问网页
    page.goto("https://example.com")
    
    # 4. 操作网页
    page.click("button#submit")
    page.fill("input[name='username']", "myuser")
    
    # 5. 等待结果
    page.wait_for_selector(".result")
    
    # 6. 获取内容
    content = page.text_content(".result")
    
    browser.close()
```

### 等待机制

Playwright最强大的特性之一是**自动等待**：

```python
# ❌ Selenium方式（不推荐）：固定等待，容易失败
time.sleep(3)  # 无论元素是否出现，都等3秒

# ✅ Playwright方式（推荐）：智能等待
page.wait_for_selector("#element")  # 最多等30秒，直到元素出现

# 更精确的等待条件
page.wait_for_selector("#element", state="visible")  # 等待可见
page.wait_for_selector("#element", state="hidden")   # 等待消失
page.wait_for_selector("#element", state="attached")  # 等待DOM中存在

# 等待特定URL
page.wait_for_url("**/success")

# 等待响应
page.wait_for_response(lambda r: "/api/data" in r.url)

# 等待函数满足条件
page.wait_for_function("document.querySelector('.count').innerText > 10")
```

---

## 🎯 实际用例

### 用例1：自动填表

```python
from playwright.sync_api import sync_playwright

def auto_fill_form(url: str, form_data: dict):
    """
    自动填写网页表单
    
    form_data格式:
    {
        "username": "myuser",
        "password": "mypass",
        "gender": "male",        # 单选按钮
        "agree": True,           # 复选框
        "country": "CN",         # 下拉菜单
        "bio": "Hello world"     # 文本域
    }
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # headless=False可以看到浏览器
        page = browser.new_page()
        
        page.goto(url)
        
        # 文本输入
        if "username" in form_data:
            page.fill('input[name="username"]', form_data["username"])
        
        if "password" in form_data:
            page.fill('input[name="password"]', form_data["password"])
        
        # 单选按钮
        if "gender" in form_data:
            page.click(f'input[name="gender"][value="{form_data["gender"]}"]')
        
        # 复选框
        if "agree" in form_data and form_data["agree"]:
            page.check('input[name="agree"]')
        
        # 下拉菜单
        if "country" in form_data:
            page.select_option('select[name="country"]', form_data["country"])
        
        # 文本域
        if "bio" in form_data:
            page.fill('textarea[name="bio"]', form_data["bio"])
        
        # 点击提交
        page.click('button[type="submit"]')
        
        # 等待成功提示
        page.wait_for_selector(".success-message", timeout=10000)
        
        result = page.text_content(".success-message")
        browser.close()
        return result
```

### 用例2：自动登录 + 数据抓取

```python
def login_and_scrape(login_url: str, username: str, password: str, target_url: str):
    """
    登录网站后访问目标页面并抓取数据
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # 1. 访问登录页
        page.goto(login_url)
        
        # 2. 填写登录表单
        page.fill('input[name="username"]', username)
        page.fill('input[name="password"]', password)
        page.click('button[type="submit"]')
        
        # 3. 等待登录完成（跳转到首页）
        page.wait_for_url("**/home", timeout=30000)
        
        # 4. 访问目标页面
        page.goto(target_url)
        
        # 5. 等待数据加载
        page.wait_for_selector(".data-table")
        
        # 6. 提取数据
        rows = page.query_selector_all(".data-table tr")
        data = []
        for row in rows:
            cols = row.query_selector_all("td")
            if cols:
                data.append([col.text_content() for col in cols])
        
        browser.close()
        return data
```

### 用例3：处理无限滚动

```python
def scroll_and_load(url: str, max_items: int = 100):
    """
    滚动页面加载更多内容（如社交媒体信息流）
    """
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url)
        
        # 等待初始内容
        page.wait_for_selector(".item", timeout=10000)
        
        # 滚动加载
        items_loaded = 0
        while items_loaded < max_items:
            # 滚动到页面底部
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            
            # 等待新内容加载（页面高度变化）
            page.wait_for_timeout(1000)  # 等待JS执行
            
            # 检查加载了多少项
            current_items = page.query_selector_all(".item")
            items_loaded = len(current_items)
            
            # 如果没有新增，尝试点击"加载更多"按钮
            if len(current_items) == items_loaded:
                load_more = page.query_selector("button.load-more")
                if load_more:
                    load_more.click()
                    page.wait_for_timeout(1000)
                else:
                    break
        
        # 提取所有内容
        items = page.query_selector_all(".item")
        return [item.text_content() for item in items]
```

---

## ⚠️ 注意事项

### 页面加载时间

```python
# 默认：page.goto会等待页面完全加载（load事件）
page.goto(url)

# 可选策略：
page.goto(url, wait_until="domcontentloaded")  # DOMContentLoaded更快
page.goto(url, wait_until="networkidle")        # 网络空闲（适合AJAX页面）
page.goto(url, wait_until="commit")             # 只要开始响应就继续
```

### iframe处理

```python
# 进入iframe
frame = page.frame(name="iframe-name")
# 或
frame = page.frame(url="**/iframe.html")

# 在iframe中操作
frame.fill('input[name="username"]', "user")

# 退出iframe，回到主文档
page.frame(None)
```

### 弹窗/对话框处理

```python
# 方法1：监听对话框（alert、confirm、prompt）
page.on("dialog", lambda dialog: dialog.accept())  # 自动接受所有对话框
page.on("dialog", lambda dialog: dialog.dismiss())  # 自动拒绝

# 方法2：处理前拦截
page.on("dialog", lambda dialog: dialog.accept_with_text("用户名"))

# 新标签页
page.on("popup", lambda popup: popup.wait_for_load())
```

---

## 🐛 常见坑

### 🔴 坑1：元素找不到（最难调试！）

**问题描述**：
`ElementNotFoundError` 或选择器匹配不到任何元素。

**原因分析**：
- 元素还没加载完成（时序问题）
- 元素在iframe中
- 元素被其他元素遮挡
- 选择器写错了

**解决方案**：

```python
# ✅ 方案1：添加等待
page.wait_for_selector("#my-button", timeout=10000)
page.click("#my-button")

# ✅ 方案2：使用更宽松的等待
page.wait_for_load_state("networkidle")  # 等待网络空闲

# ✅ 方案3：检查元素是否可点击
page.click("#my-button", state="visible")

# ✅ 方案4：使用JavaScript直接点击（绕过可见性检查）
page.evaluate('document.querySelector("#my-button").click()')

# ✅ 方案5：调试，截图看页面状态
page.screenshot(path="debug.png")

# ✅ 方案6：打印页面HTML
print(page.content())
```

### 🔴 坑2：页面结构变化

**问题描述**：
昨天还能运行的自动化脚本，今天突然失败了。

**原因**：
网站更新了UI，class名变了，ID变了，或者布局调整了。

**解决方案**：
- 使用更稳定的选择器（语义化的data-testid、自定义属性）
- 添加异常处理和重试
- 使用更宽松的XPath（模糊匹配）

```python
# ❌ 不稳定的选择器
page.click(".btn-primary-large-submit")

# ✅ 更稳定的选择器
page.click("[data-testid='submit-button']")

# ✅ XPath模糊匹配
page.click("//button[contains(@class, 'submit')]")

# ✅ 包含特定文本
page.click("text=提交")
```

### 🔴 坑3：超时问题

**问题描述**：
`TimeoutError: Timeout exceeded`

**原因**：
- 网络慢
- 服务器响应慢
- 元素永远不会出现（业务逻辑问题）

**解决方案**：

```python
# 增加超时时间
page.wait_for_selector("#element", timeout=60000)  # 60秒

# 禁用超时
page.wait_for_selector("#element", timeout=0)

# 用try-catch包装
try:
    page.wait_for_selector("#success", timeout=5000)
except:
    # 失败了，但继续执行
    pass
```

### 🔴 坑4：文件上传

**问题描述**：
无法处理`<input type="file">`的文件上传。

**解决方案**：

```python
# 直接设置文件路径
page.set_input_files('input[type="file"]', "/path/to/file.pdf")

# 多个文件
page.set_input_files('input[type="file"]', ["file1.pdf", "file2.pdf"])

# 清除文件
page.set_input_files('input[type="file"]', [])
```

### 🔴 坑5：HEADLESS模式问题

**问题描述**：
在服务器上headless运行正常，但本地调试时headless模式行为不同。

**原因**：
浏览器在不同环境下行为可能有差异（字体、GPU、分辨率等）。

**解决方案**：

```python
# 模拟移动设备
from playwright.sync_api import sync_playwright
from devices import devices

with sync_playwright() as p:
    iphone = p.devices['iPhone 12']
    browser = p.chromium.launch()
    context = browser.new_context(**iphone)
    page = context.new_page()
    
    # 现在page的行为会像iPhone上的Safari
```

### 🔴 坑6：内存泄漏

**问题描述**：
长时间运行的自动化脚本内存持续增长。

**原因**：
- 每个页面/上下文消耗内存
- JavaScript对象没有释放
- 监听器没有移除

**解决方案**：

```python
# 每个任务用完关闭页面
browser = p.chromium.launch()
for url in urls:
    page = browser.new_page()
    try:
        page.goto(url)
        # 处理...
    finally:
        page.close()  # 及时关闭

# 或者使用上下文管理器
with browser.new_page() as page:
    page.goto(url)
    # 自动关闭
```

---

## ✅ 验收标准

完成今天的学习后，你能够：

- [ ] **理解Playwright vs Selenium的区别**，知道为什么Playwright更现代
- [ ] **安装并运行Playwright**，成功打开第一个浏览器
- [ ] **实现基本的页面操作**：goto, click, fill, wait
- [ ] **处理动态内容**，等待元素出现（wait_for_selector）
- [ ] **实现自动填表**，模拟用户登录场景
- [ ] **处理弹窗和iframe**，知道如何处理对话框
- [ ] **处理文件上传**，正确使用set_input_files
- [ ] **写出健壮的自动化脚本**，包含错误处理和重试机制

---

## 📚 拓展阅读

### 官方资源
- [Playwright官方文档](https://playwright.dev/python/) - Python版官方文档
- [Playwright API参考](https://playwright.dev/python/api/class-playwright/) - 完整API列表
- [Playwright录制工具](https://playwright.dev/python/docs/codegen) - 自动生成代码

### 学习资源
- [Playwright vs Selenium对比](https://www.lambdatest.com/blog/playwright-vs-selenium/)
- [Playwright最佳实践](https://playwright.dev/python/docs/best-practices)

### 进阶主题
- **Page Object模式**：用面向对象的方式组织自动化代码
- **测试框架集成**：与pytest、unittest集成
- **并行执行**：同时运行多个浏览器实例
- **视觉回归测试**：截图对比检测UI变化

---

**下一节预告**：Day 14我们将迎来Week 2的大项目——把Memory Agent + Browser Agent组合起来，构建一个真正的**研究助手**！
