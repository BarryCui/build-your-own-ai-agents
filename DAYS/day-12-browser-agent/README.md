# 🌐 Day 12: Browser Agent — 让Agent上网

---

## 🎯 今日目标

在Day 11中我们让Agent拥有了"记忆"能力，今天我们要让Agent拥有"视力"——能够访问网页、提取信息。一个真正的AI助手不应该只局限于训练数据，它应该能够：

1. **访问任意网页** — 打开一个URL，获取网页内容
2. **提取结构化信息** — 从HTML中提取标题、段落、链接等
3. **搜索互联网** — 找到相关的网页资源
4. **处理各种网页结构** — 博客、新闻、电商、论坛等

---

## 💡 理论讲解

### 🌐 Browser Agent是什么？

Browser Agent是一种特殊的Agent，它能够与网页交互。就像人类用户打开浏览器浏览网页一样，Browser Agent可以：

```
用户请求 → Browser Agent → 打开网页 → 提取信息 → 返回结构化结果
```

**为什么需要Browser Agent？**

普通LLM的局限：
- 知识截止到训练日期
- 无法访问实时信息（股价、天气、新闻）
- 无法获取付费/私有内容

Browser Agent的解决方案：
- 实时访问任意网页
- 获取最新信息
- 访问特定领域/私有的内容

### 📡 HTTP请求流程

当你在浏览器中输入一个URL并访问时，背后发生了什么？

```
1. DNS解析
   www.example.com → IP地址（如 93.184.216.34）

2. TCP连接
   与服务器建立TCP连接（三次握手）

3. HTTP请求
   发送HTTP请求报文：
   GET /index.html HTTP/1.1
   Host: www.example.com
   Accept: text/html

4. 服务器响应
   返回HTTP响应：
   HTTP/1.1 200 OK
   Content-Type: text/html
   [网页HTML内容]

5. 浏览器渲染
   解析HTML → 下载CSS/JS → 渲染页面
```

用Python的`requests`库可以完成这个过程：

```python
import requests

response = requests.get("https://www.example.com")
print(response.status_code)  # 200 表示成功
print(response.text)         # 网页的HTML内容
```

### 🔍 两种网页获取方式对比

| 方式 | 工具 | 原理 | 优点 | 缺点 |
|------|------|------|------|------|
| **API抓取** | requests + BeautifulSoup | 发送HTTP请求，获取HTML | 速度快、资源少、可批量 | 无法处理JS渲染 |
| **浏览器自动化** | Selenium / Playwright | 真实浏览器执行JS | 能处理任何网页 | 速度慢、资源多 |

**什么时候用哪种？**

- 用 **API抓取**：
  - 静态网页（新闻、博客、文档）
  - 需要快速获取大量页面
  - 服务器资源有限

- 用 **浏览器自动化**：
  - JavaScript渲染的页面（React/Vue应用）
  - 需要登录/会话
  - 需要点击、填表等交互

---

## 💻 代码实现：BrowserAgent类

### 核心功能

```python
class BrowserAgent:
    """能够访问网页并提取信息的Agent"""
    
    def fetch_page(self, url: str) -> str:
        """获取网页的HTML内容"""
        
    def extract_text(self, html: str, selector: str) -> list:
        """用CSS选择器提取文本"""
        
    def search(self, query: str) -> list:
        """搜索互联网，返回相关网页"""
```

### 完整代码请见 `code.py`

---

## 📝 信息提取策略

### CSS选择器

CSS选择器是提取网页信息最常用的工具：

```python
from bs4 import BeautifulSoup

html = """
<html>
    <div class="article">
        <h1 class="title">文章标题</h1>
        <p class="content">文章内容...</p>
        <a href="/page2">下一页</a>
    </div>
</html>
"""

soup = BeautifulSoup(html, 'html.parser')

# 提取所有标题
titles = soup.select('h1.title')  # → [<h1 class="title">文章标题</h1>]

# 提取所有段落
paragraphs = soup.select('p.content')  # → [<p class="content">文章内容...</p>]

# 提取所有链接
links = soup.select('a[href]')  # → [<a href="/page2">下一页</a>]
```

### XPath

XPath是另一种强大的定位语言：

```python
from lxml import etree

tree = etree.HTML(html)

# 选择所有div下的p元素
paragraphs = tree.xpath('//div/p')

# 选择class为"content"的元素
content = tree.xpath('//*[@class="content"]')

# 提取文本
text = tree.xpath('string(//div[@class="article"])')  # 所有文本拼接
```

### 正则表达式

当需要提取特定格式的数据时：

```python
import re

html = """
<div>价格: ¥199.00</div>
<div>评论数: 1,234条</div>
"""

# 提取价格
price = re.search(r'价格[：:]\s*¥?([\d,]+\.?\d*)', html)
if price:
    print(f"价格: {price.group(1)}")  # 199.00

# 提取评论数
comments = re.search(r'评论数[：:]\s*([\d,]+)', html)
if comments:
    print(f"评论: {comments.group(1)}")  # 1,234
```

---

## ⚠️ 伦理和法律边界

**重要提醒**：网页抓取涉及法律和伦理问题！

### 法律风险

1. **版权法**：抓取的内容可能受版权保护
2. **计算机欺诈法**：绕过技术保护措施（如登录墙）可能违法
3. **服务条款**：很多网站禁止抓取，违反可能承担民事责任

### 道德准则

1. **尊重robots.txt**：
   ```
   robots.txt 是网站声明哪些页面可以抓取的协议
   访问 https://example.com/robots.txt 查看
   ```

2. **控制请求频率**：
   ```python
   import time
   time.sleep(1)  # 每秒最多1个请求
   ```

3. **识别身份**：
   ```python
   headers = {
       'User-Agent': 'YourBot/1.0 (contact@example.com)'
   }
   ```

4. **只抓取必要数据**：不要"过度抓取"

### 安全建议

- 使用公开API而不是强行抓取
- 遵守网站的`robots.txt`
- 设置合理的请求间隔
- 必要时先联系网站获取授权

---

## 🐛 常见坑

### 🔴 坑1：反爬虫机制

**问题描述**：
网站返回403 Forbidden、418 I'm a teapot，或要求验证码。

**原因**：
- 没有设置User-Agent（默认的Python请求被识别）
- 请求太频繁被封IP
- 触发了网站的反爬机制

**解决方案**：

```python
import requests
from fake_useragent import UserAgent

ua = UserAgent()
headers = {
    'User-Agent': ua.random,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

response = requests.get(url, headers=headers, timeout=10)

# 如果被封，换IP或使用代理
proxies = {
    'http': 'http://proxy.example.com:8080',
    'https': 'http://proxy.example.com:8080'
}
response = requests.get(url, proxies=proxies)
```

### 🔴 坑2：JavaScript渲染页面

**问题描述**：
网页内容是用JavaScript动态生成的，直接请求HTML只能看到空壳。

**例子**：
- 单页应用（SPA）：React、Vue、Angular构建的应用
- 无限滚动页面
- 懒加载图片

**解决方案**：

方案1：用Selenium/Playwright（真正的浏览器）
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("https://example.com")
    content = page.content()  # 等待JS执行完的HTML
```

方案2：尝试找API接口
```python
# F12打开开发者工具 → Network → 找XHR/Fetch请求
# 有些数据是通过API加载的，可以直接调用API
response = requests.get("https://api.example.com/data")
data = response.json()
```

### 🔴 坑3：编码问题

**问题描述**：
中文显示为乱码：`æ¥ç®ææ¡` 或 `ä½ å¥½`

**原因**：
- 服务器没有正确声明编码
- HTTP头中的charset与实际HTML中的不一致

**解决方案**：

```python
# 方案1：让requests自动检测
response = requests.get(url)
response.encoding = response.apparent_encoding  # 自动检测

# 方案2：强制指定编码
response = requests.get(url)
response.encoding = 'utf-8'

# 方案3：直接解码bytes
html = response.content.decode('utf-8', errors='ignore')
```

### 🔴 坑4：页面结构变化

**问题描述**：
昨天还能正常提取的页面，今天突然报错或返回空结果。

**原因**：
- 网站改版，CSS类名或结构变了
- 开发者修改了HTML结构

**解决方案**：
- 使用更稳定的选择器（如id、语义化标签）
- 添加错误处理和重试机制
- 定期检查和更新选择器

```python
def safe_extract(soup, selector, default=None):
    """安全的提取，带默认值"""
    try:
        element = soup.select_one(selector)
        return element.text.strip() if element else default
    except Exception:
        return default
```

### 🔴 坑5：超时和连接错误

**问题描述**：
请求卡住很久，或者抛出ConnectionError。

**解决方案**：

```python
# 设置合理的超时
response = requests.get(url, timeout=(3.05, 10))
# 3.05秒连接超时，10秒读取超时

# 使用重试机制
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
session.mount('http://', HTTPAdapter(max_retries=retries))

response = session.get(url)
```

### 🔴 坑6：SSL证书问题

**问题描述**：
`SSL: CERTIFICATE_VERIFY_FAILED` 错误。

**解决方案**：

```python
# 方案1：忽略SSL验证（不推荐用于敏感场景）
response = requests.get(url, verify=False)

# 方案2：安装证书
# Mac: /Applications/Python\ 3.x/Install\ Certificates.command
# Ubuntu: sudo apt-get install ca-certificates

# 方案3：指定证书路径
response = requests.get(url, verify='/path/to/certificate.crt')
```

### 🔴 坑7：IP限流（Rate Limiting）

**问题描述**：
请求频率过快，网站直接返回429 Too Many Requests。

**原因**：
- 短时间内发送大量请求
- 触发了服务器端IP级别的速率限制

**解决方案**：

```python
import time
from ratelimit import limits, sleep_and_retry

@sleep_and_retry
@limits(calls=10, period=60)  # 60秒内最多10次请求
def fetch_with_limit(url):
    response = requests.get(url, headers=headers)
    if response.status_code == 429:
        time.sleep(60)  # 等待1分钟
        raise Exception("Rate limited, please wait")
    return response
```

### 🔴 坑8：Cookie和登录态处理

**问题描述**：
需要登录才能访问的页面，爬虫无法获取受限内容。

**解决方案**：

```python
# 方案1：手动提供Cookie
cookies = {
    'session_id': 'abc123...',
    'user_token': 'xyz...'
}
response = requests.get(url, cookies=cookies)

# 方案2：先登录获取Cookie（使用Session保持状态）
session = requests.Session()
# 先 POST 登录表单
session.post(login_url, data={'username': 'user', 'password': 'pass'})
# 然后用同一个session访问其他页面
response = session.get(restricted_url)
```

### 🔴 坑9：重定向处理

**问题描述**：
请求被自动重定向到其他页面，导致拿到错误内容或进入无限循环。

**解决方案**：

```python
# 禁用自动重定向，查看重定向历史
response = requests.get(url, allow_redirects=False)
print(response.headers.get('Location'))  # 查看重定向目标

# 或者使用Session自动处理重定向，但记录历史
session = requests.Session()
response = session.get(url)
print(f"最终URL: {response.url}")
print(f"重定向历史: {response.history}")
```

---

## ✅ 验收标准

完成今天的学习后，你能够：

- [ ] **理解HTTP请求流程**，知道GET请求和响应的基本结构
- [ ] **使用requests库获取网页**，处理响应状态码
- [ ] **使用BeautifulSoup解析HTML**，用CSS选择器提取信息
- [ ] **处理常见的反爬虫情况**，设置User-Agent、处理编码
- [ ] **实现一个简单的BrowserAgent类**，能够fetch和extract
- [ ] **了解Browser Agent vs 浏览器自动化的区别**，知道何时用哪种
- [ ] **遵守网页抓取的伦理规范**，尊重robots.txt、控制频率
- [ ] **能够处理错误和异常**，写出健壮的抓取代码
- [ ] **能用requests获取网页内容**，支持各种编码和格式
- [ ] **能用BeautifulSoup提取结构化信息**，准确定位DOM元素
- [ ] **能实现超时和重试机制**，避免请求卡死
- [ ] **能处理IP限流**，合理控制请求频率

---

## 💡 使用示例

### 完整BrowserAgent示例

```python
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import Optional, List, Dict
import time

class BrowserAgent:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
    
    def fetch(self, url: str, timeout: int = 10, retry: int = 3) -> Optional[str]:
        """获取网页内容，带重试机制"""
        for attempt in range(retry):
            try:
                self.session.headers['User-Agent'] = self.ua.random
                response = self.session.get(url, timeout=timeout)
                response.raise_for_status()
                response.encoding = response.apparent_encoding or 'utf-8'
                return response.text
            except Exception as e:
                print(f"尝试 {attempt+1}/{retry} 失败: {e}")
                if attempt < retry - 1:
                    time.sleep(2 ** attempt)  # 指数退避
        return None
    
    def extract(self, html: str, selectors: List[str]) -> Dict[str, str]:
        """从HTML中提取结构化信息"""
        soup = BeautifulSoup(html, 'lxml')
        result = {}
        for selector in selectors:
            element = soup.select_one(selector)
            result[selector] = element.text.strip() if element else None
        return result

# 使用示例：抓取新闻网站
agent = BrowserAgent()
html = agent.fetch("https://news.ycombinator.com/")
if html:
    items = agent.extract(html, ['.titleline > a', '.score'])
    print(items)
```

---

## 📚 拓展阅读

### 工具库
- [requests文档](https://docs.python-requests.org/) - Python HTTP库官方文档
- [BeautifulSoup文档](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) - HTML解析库
- [lxml文档](https://lxml.de/) - 高性能XML/HTML处理库
- [Playwright文档](https://playwright.dev/python/) - 浏览器自动化框架

### 学习资源
- [MDN Web Docs - HTTP](https://developer.mozilla.org/zh-CN/docs/Web/HTTP) - HTTP协议详解
- [CSS选择器速查表](https://flukeout.github.io/) - 互动CSS选择器学习
- [XPath教程](https://www.w3school.com.cn/xpath/) - XPath入门

### 反爬虫与应对
- [robots.txt协议](https://en.wikipedia.org/wiki/Robots_exclusion_standard)
- [浏览器开发者工具教程](https://developer.chrome.com/docs/devtools/)

### 进阶主题
- **代理池**：轮换多个IP避免被封
- **分布式爬虫**：Scrapy + Redis构建大规模爬虫
- **验证码识别**：OCR或打码平台
- **登录态处理**：Cookie和Session管理

---

**下一节预告**：我们将学习Browser Agent的进阶版本——能够"操作"网页的自动化Agent，包括点击、填表、滚动等交互操作！
