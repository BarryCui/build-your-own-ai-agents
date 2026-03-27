#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Day 12: Browser Agent — 让Agent上网
======================================
本代码演示如何让Agent访问网页、提取信息。

核心概念：
1. HTTP请求：浏览器与服务器通信的基础协议
2. BeautifulSoup：解析HTML、提取数据的工具
3. CSS选择器：通过标签名、类名、ID定位HTML元素
4. 反爬虫应对：User-Agent、编码处理、超时设置

作者：AI Agent课程
"""

import time
import json
import re
import os
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse

# ============================================================
# 理论讲解：浏览器访问网页的原理
# ============================================================
#
# 当你在浏览器地址栏输入 https://example.com 并回车时：
#
# 1. DNS解析：将域名转换为IP地址
#    example.com → 93.184.216.34
#
# 2. 建立TCP连接：通过三次握手与服务器建立连接
#
# 3. 发送HTTP请求：
#    GET / HTTP/1.1
#    Host: example.com
#    User-Agent: Mozilla/5.0...
#    Accept: text/html
#
# 4. 接收HTTP响应：
#    HTTP/1.1 200 OK
#    Content-Type: text/html
#    [HTML内容]
#
# 5. 浏览器解析HTML，渲染页面
#
# 我们用Python的requests库模拟这个过程！

# ============================================================
# 第一部分：HTTP请求基础
# ============================================================

def demo_http_basics():
    """
    HTTP请求基础演示
    展示如何发送GET请求、处理响应、查看状态码
    """
    print("\n" + "="*60)
    print("📡 第一部分：HTTP请求基础")
    print("="*60)
    
    # 尝试导入requests
    try:
        import requests
        print("✅ requests库已安装")
    except ImportError:
        print("❌ requests未安装，请运行：pip install requests")
        print("Demo模式将使用模拟数据继续演示...")
        return None
    
    # 简单的GET请求
    url = "https://httpbin.org/get"
    print(f"\n发送GET请求: {url}")
    
    try:
        # 基本的GET请求
        response = requests.get(url, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print(f"响应头 Content-Type: {response.headers.get('Content-Type')}")
        print(f"响应长度: {len(response.text)} 字符")
        print(f"\n响应内容（JSON格式）:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False)[:500])
        
        return response
        
    except requests.exceptions.Timeout:
        print("❌ 请求超时（网络慢或服务器无响应）")
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败（网络问题或URL错误）")
    except Exception as e:
        print(f"❌ 请求失败: {e}")
    
    return None


def demo_http_headers():
    """
    HTTP请求头演示
    展示如何设置User-Agent等请求头，模拟浏览器
    """
    print("\n" + "-"*40)
    print("HTTP请求头设置")
    print("-"*40)
    
    try:
        import requests
    except ImportError:
        return None
    
    url = "https://httpbin.org/headers"
    
    # 不带请求头（Python默认的User-Agent）
    response1 = requests.get(url, timeout=10)
    print("\n❌ 不带请求头（暴露了Python）:")
    headers1 = response1.json()
    print(f"   User-Agent: {headers1.get('headers', {}).get('User-Agent', 'N/A')}")
    
    # 带请求头（模拟真实浏览器）
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
    }
    
    response2 = requests.get(url, headers=headers, timeout=10)
    print("\n✅ 带请求头（模拟了真实浏览器）:")
    headers2 = response2.json()
    print(f"   User-Agent: {headers2.get('headers', {}).get('User-Agent', 'N/A')}")


# ============================================================
# 第二部分：BeautifulSoup HTML解析
# ============================================================

def demo_beautifulsoup():
    """
    BeautifulSoup基础演示
    展示如何解析HTML、用CSS选择器提取数据
    """
    print("\n" + "="*60)
    print("🔍 第二部分：BeautifulSoup HTML解析")
    print("="*60)
    
    # 尝试导入BeautifulSoup
    try:
        from bs4 import BeautifulSoup
        print("✅ BeautifulSoup已安装")
    except ImportError:
        print("❌ BeautifulSoup未安装，请运行：pip install beautifulsoup4")
        return None
    
    # 示例HTML（模拟一个新闻网站）
    sample_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>新闻网站首页</title>
    </head>
    <body>
        <header class="site-header">
            <h1 class="logo">新闻头条</h1>
            <nav class="main-nav">
                <a href="/category/politics">国内</a>
                <a href="/category/world">国际</a>
                <a href="/category/tech">科技</a>
            </nav>
        </header>
        
        <main class="content">
            <article class="featured">
                <h2 class="article-title">
                    <a href="/article/12345">人工智能在医疗领域取得突破性进展</a>
                </h2>
                <p class="article-summary">科学家们利用深度学习技术，成功开发出一种能够早期检测癌症的人工智能系统...</p>
                <div class="article-meta">
                    <span class="author">张博士</span>
                    <span class="date">2024-01-15</span>
                    <span class="views">阅读: 10,234</span>
                </div>
            </article>
            
            <article class="regular">
                <h2 class="article-title">
                    <a href="/article/12346">全球气候变化报告发布</a>
                </h2>
                <p class="article-summary">联合国气候变化框架公约发布了最新报告，指出全球变暖趋势仍在持续...</p>
                <div class="article-meta">
                    <span class="author">李记者</span>
                    <span class="date">2024-01-14</span>
                    <span class="views">阅读: 8,765</span>
                </div>
            </article>
            
            <div class="sidebar">
                <h3>热门话题</h3>
                <ul class="hot-topics">
                    <li><a href="/topic/ai">#人工智能#</a></li>
                    <li><a href="/topic/climate">#气候变化#</a></li>
                    <li><a href="/topic/space">#太空探索#</a></li>
                </ul>
            </div>
        </main>
        
        <footer>
            <p>© 2024 新闻头条 - 版权声明</p>
        </footer>
    </body>
    </html>
    """
    
    # 解析HTML
    soup = BeautifulSoup(sample_html, 'html.parser')
    
    print("\n📌 提取页面标题:")
    title = soup.select_one('title')
    print(f"   {title.text if title else 'N/A'}")
    
    print("\n📌 提取所有导航链接:")
    nav_links = soup.select('nav.main-nav a')
    for link in nav_links:
        print(f"   - {link.text}: {link.get('href')}")
    
    print("\n📌 提取所有文章标题和链接:")
    articles = soup.select('article.article-title a')
    for article in articles:
        print(f"   - {article.text}")
        print(f"     链接: {article.get('href')}")
    
    print("\n📌 提取文章摘要（第一篇）:")
    summary = soup.select_one('article.featured p.article-summary')
    print(f"   {summary.text if summary else 'N/A'}")
    
    print("\n📌 提取所有作者:")
    authors = soup.select('.author')
    for author in authors:
        print(f"   - {author.text}")
    
    print("\n📌 提取热门话题:")
    topics = soup.select('ul.hot-topics a')
    for topic in topics:
        print(f"   - {topic.text.strip()}")
    
    return soup


# ============================================================
# 第三部分：BrowserAgent完整实现
# ============================================================

class BrowserAgent:
    """
    Browser Agent：能够访问网页并提取信息的Agent
    
    核心能力：
    1. fetch_page()  - 获取网页HTML内容
    2. extract()     - 用CSS选择器提取数据
    3. search()      - 搜索互联网
    
    使用场景：
    - 提取新闻文章内容
    - 获取商品价格信息
    - 收集网页上的链接
    - 监控网页变化
    """
    
    def __init__(
        self,
        name: str = "浏览助手",
        user_agent: str = None,
        timeout: int = 10,
        use_proxy: bool = False,
        proxy_url: str = None
    ):
        """
        初始化BrowserAgent
        
        Args:
            name: Agent名称
            user_agent: 自定义User-Agent（用于模拟浏览器）
            timeout: 请求超时时间（秒）
            use_proxy: 是否使用代理
            proxy_url: 代理服务器地址
        """
        self.name = name
        self.timeout = timeout
        
        # 默认的浏览器User-Agent
        self.default_ua = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        
        self.user_agent = user_agent or self.default_ua
        self.use_proxy = use_proxy
        self.proxy_url = proxy_url
        
        # 尝试导入requests和BeautifulSoup
        self._check_dependencies()
        
        # 创建session（可以复用连接，提高性能）
        self.session = None
        
        print(f"\n🤖 初始化 {self.name}")
        print(f"   User-Agent: {self.user_agent[:50]}...")
        print(f"   超时设置: {timeout}秒")
        print(f"   代理: {'已启用' if use_proxy else '未使用'}")
    
    def _check_dependencies(self):
        """检查必要的依赖库是否安装"""
        self.requests_available = False
        self.bs4_available = False
        
        try:
            import requests
            self.requests_available = True
            print("✅ requests库可用")
        except ImportError:
            print("⚠️  requests未安装，部分功能不可用")
        
        try:
            from bs4 import BeautifulSoup
            self.bs4_available = True
            print("✅ BeautifulSoup可用")
        except ImportError:
            print("⚠️  BeautifulSoup未安装，部分功能不可用")
    
    def _get_session(self):
        """获取或创建requests session"""
        if not self.requests_available:
            return None
        
        if self.session is None:
            self.session = requests.Session()
            
            # 设置默认的请求头
            self.session.headers.update({
                'User-Agent': self.user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
            })
            
            # 设置重试策略
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry
            
            retries = Retry(
                total=3,
                backoff_factor=0.5,
                status_forcelist=[500, 502, 503, 504],
                allowed_methods=["HEAD", "GET", "OPTIONS"]
            )
            adapter = HTTPAdapter(max_retries=retries)
            self.session.mount('http://', adapter)
            self.session.mount('https://', adapter)
        
        return self.session
    
    def fetch_page(self, url: str) -> Dict:
        """
        获取网页内容
        
        Args:
            url: 网页URL
        
        Returns:
            包含状态和内容的字典:
            {
                "success": True/False,
                "url": 实际访问的URL（可能因为重定向而变化）,
                "status_code": HTTP状态码,
                "html": 网页HTML内容,
                "error": 错误信息（如果失败）
            }
        """
        if not self.requests_available:
            return {
                "success": False,
                "url": url,
                "error": "requests库不可用"
            }
        
        session = self._get_session()
        if session is None:
            return {"success": False, "url": url, "error": "无法创建session"}
        
        # 构建请求配置
        config = {
            'timeout': self.timeout,
            'allow_redirects': True,
        }
        
        if self.use_proxy and self.proxy_url:
            config['proxies'] = {
                'http': self.proxy_url,
                'https': self.proxy_url
            }
        
        try:
            print(f"🔄 正在请求: {url}")
            
            response = session.get(url, **config)
            
            # 自动处理编码
            response.encoding = response.apparent_encoding
            
            result = {
                "success": response.status_code == 200,
                "url": response.url,  # 可能是重定向后的URL
                "status_code": response.status_code,
                "html": response.text,
                "final_url": response.url
            }
            
            if response.status_code == 200:
                print(f"✅ 成功获取页面 ({len(response.text)} 字符)")
            else:
                print(f"⚠️  页面返回状态码 {response.status_code}")
            
            return result
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "url": url,
                "error": f"请求超时（>{self.timeout}秒）"
            }
        except requests.exceptions.ConnectionError as e:
            return {
                "success": False,
                "url": url,
                "error": f"连接失败: {str(e)[:100]}"
            }
        except requests.exceptions.HTTPError as e:
            return {
                "success": False,
                "url": url,
                "error": f"HTTP错误: {e}"
            }
        except Exception as e:
            return {
                "success": False,
                "url": url,
                "error": f"未知错误: {str(e)[:100]}"
            }
    
    def extract(self, html: str, selectors: Dict[str, str]) -> Dict[str, any]:
        """
        从HTML中提取数据
        
        Args:
            html: 网页HTML内容
            selectors: CSS选择器字典，格式 {"字段名": "选择器"}
            例如: {"title": "h1", "links": "a[href]", "content": "div.article"}
        
        Returns:
            提取结果字典
        """
        if not self.bs4_available:
            return {"error": "BeautifulSoup不可用"}
        
        from bs4 import BeautifulSoup
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
        except Exception as e:
            return {"error": f"HTML解析失败: {e}"}
        
        results = {}
        
        for field_name, selector in selectors.items():
            try:
                if selector.startswith('re:'):
                    # 正则表达式提取
                    pattern = selector[3:]
                    matches = re.findall(pattern, html)
                    results[field_name] = matches
                else:
                    # CSS选择器提取
                    elements = soup.select(selector)
                    
                    if elements:
                        if len(elements) == 1:
                            # 单元素：返回文本
                            results[field_name] = elements[0].get_text(strip=True)
                        else:
                            # 多元素：返回列表
                            results[field_name] = [
                                {
                                    "text": el.get_text(strip=True),
                                    "href": el.get('href', ''),
                                    "html": str(el)
                                } if el.name == 'a' else el.get_text(strip=True)
                                for el in elements
                            ]
                    else:
                        results[field_name] = None
            
            except Exception as e:
                results[field_name] = f"提取错误: {str(e)}"
        
        return results
    
    def extract_article(self, html: str) -> Dict:
        """
        专门用于提取文章内容（新闻、博客等）
        尝试多种常见的选择器组合
        
        Args:
            html: 网页HTML
        
        Returns:
            提取的文章信息
        """
        if not self.bs4_available:
            return {"error": "BeautifulSoup不可用"}
        
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        # 尝试多种选择器提取标题
        title = None
        titleSelectors = [
            'h1.article-title', 'h1.title', 'h1',           # 类名选择器
            '[itemprop="headline"]',                        # 结构化数据
            'article h1', '.post-title',                   # 嵌套选择器
            'meta[property="og:title"]',                    # Open Graph
        ]
        
        for selector in titleSelectors:
            if selector.startswith('meta'):
                el = soup.select_one(selector)
                title = el.get('content', '').strip() if el else None
            else:
                el = soup.select_one(selector)
                title = el.get_text(strip=True) if el else None
            
            if title:
                break
        
        # 提取文章内容（尝试多种容器）
        content = None
        contentSelectors = [
            'article .content', 'article', '.article-content',
            '.post-content', '.entry-content', 'main',
            '[itemprop="articleBody"]'
        ]
        
        for selector in contentSelectors:
            el = soup.select_one(selector)
            if el:
                # 提取所有段落文本
                paragraphs = el.select('p')
                if paragraphs:
                    content = '\n\n'.join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
                    break
                else:
                    content = el.get_text(strip=True)
                    break
        
        # 提取发布日期
        date = None
        dateSelectors = [
            'time[datetime]', '.article-date', '.post-date',
            '[itemprop="datePublished"]', 'meta[name="date"]'
        ]
        
        for selector in dateSelectors:
            el = soup.select_one(selector)
            if el:
                if el.name == 'time':
                    date = el.get('datetime', '') or el.get_text(strip=True)
                elif el.name == 'meta':
                    date = el.get('content', '').strip()
                else:
                    date = el.get_text(strip=True)
                break
        
        # 提取作者
        author = None
        authorSelectors = [
            '.author', '.article-author', '[rel="author"]',
            '[itemprop="author"]', 'meta[name="author"]'
        ]
        
        for selector in authorSelectors:
            el = soup.select_one(selector)
            if el:
                if el.name == 'meta':
                    author = el.get('content', '').strip()
                else:
                    author = el.get_text(strip=True)
                break
        
        return {
            "title": title or "未找到标题",
            "content": content or "未找到内容",
            "date": date,
            "author": author,
            "url": None  # 调用者需要传入
        }
    
    def extract_links(self, html: str, base_url: str = "") -> List[Dict]:
        """
        提取页面中所有链接
        
        Args:
            html: 网页HTML
            base_url: 用于将相对URL转换为绝对URL
        
        Returns:
            链接列表，每项包含 text 和 href
        """
        if not self.bs4_available:
            return []
        
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        links = []
        for a in soup.select('a[href]'):
            href = a.get('href', '')
            
            # 转换为绝对URL
            if base_url:
                href = urljoin(base_url, href)
            
            links.append({
                "text": a.get_text(strip=True) or href,
                "href": href
            })
        
        return links
    
    def search(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        模拟搜索功能（实际应调用搜索引擎API）
        
        注意：这是一个Demo实现，实际项目中应该：
        1. 使用Google Custom Search API
        2. 使用DuckDuckGo API
        3. 使用SerpAPI等付费服务
        
        Args:
            query: 搜索关键词
            num_results: 返回的结果数量
        
        Returns:
            搜索结果列表，每项包含 title, url, snippet
        """
        print(f"\n🔍 模拟搜索: {query}")
        
        # Demo模式：返回模拟的搜索结果
        # 实际项目中，这里应该调用真实的搜索API
        demo_results = [
            {
                "title": f"关于'{query}'的最新研究进展",
                "url": "https://example.com/research-1",
                "snippet": f"本文介绍了{query}领域的最新研究进展，包括理论基础和实际应用案例..."
            },
            {
                "title": f"{query}完全入门指南",
                "url": "https://example.com/guide-1",
                "snippet": f"这是一份关于{query}的完整入门指南，适合初学者阅读..."
            },
            {
                "title": f"为什么{query}如此重要？",
                "url": "https://example.com/why-1",
                "snippet": f"{query}在当今社会扮演着越来越重要的角色，本文将深入分析其价值..."
            },
        ]
        
        return demo_results[:num_results]
    
    def crawl_site(self, url: str, selectors: Dict[str, str], max_pages: int = 5) -> List[Dict]:
        """
        批量抓取网站页面
        
        Args:
            url: 起始URL
            selectors: 提取选择器
            max_pages: 最大抓取页面数
        
        Returns:
            抓取结果列表
        """
        results = []
        visited = set()
        to_visit = [url]
        
        while to_visit and len(results) < max_pages:
            current_url = to_visit.pop(0)
            
            if current_url in visited:
                continue
            
            visited.add(current_url)
            
            # 获取页面
            page_result = self.fetch_page(current_url)
            
            if not page_result["success"]:
                continue
            
            # 提取数据
            data = self.extract(page_result["html"], selectors)
            data["_url"] = current_url
            results.append(data)
            
            # 提取新链接
            links = self.extract_links(page_result["html"], current_url)
            for link in links[:3]:  # 限制每个页面最多加3个新链接
                href = link["href"]
                if href not in visited and href.startswith("http"):
                    to_visit.append(href)
            
            # 礼貌性延迟
            time.sleep(1)
        
        return results
    
    def close(self):
        """关闭session，释放资源"""
        if self.session:
            self.session.close()
            print("🔒 BrowserAgent已关闭")


# ============================================================
# 第四部分：演示和使用示例
# ============================================================

def demo_browser_agent_usage():
    """
    演示BrowserAgent的各种使用方法
    """
    print("\n" + "="*60)
    print("🌐 BrowserAgent使用演示")
    print("="*60)
    
    # 创建BrowserAgent实例
    agent = BrowserAgent(name="网页助手")
    
    # Demo模式HTML（模拟一个网页）
    demo_html = """
    <html>
    <head><title>示例网页</title></head>
    <body>
        <header>
            <h1>欢迎访问示例网站</h1>
            <nav>
                <a href="/about">关于我们</a>
                <a href="/products">产品</a>
                <a href="/contact">联系我们</a>
            </nav>
        </header>
        
        <main>
            <article>
                <h2 class="article-title">人工智能的未来</h2>
                <p class="article-content">
                    人工智能技术正在快速发展，从机器学习到深度学习，
                    再到大语言模型，AI的能力在不断提升。本文将探讨
                    人工智能的未来发展趋势和潜在影响。
                </p>
                <div class="article-meta">
                    <span class="author">作者: 张博士</span>
                    <span class="date">2024-01-15</span>
                </div>
            </article>
            
            <aside class="sidebar">
                <h3>热门文章</h3>
                <ul>
                    <li><a href="/article/1">深度学习入门</a></li>
                    <li><a href="/article/2">自然语言处理基础</a></li>
                    <li><a href="/article/3">计算机视觉应用</a></li>
                </ul>
            </aside>
        </main>
    </body>
    </html>
    """
    
    # 使用1: 提取特定数据
    print("\n📌 使用1: 提取特定数据")
    selectors = {
        "page_title": "title",
        "main_heading": "h1",
        "nav_links": "nav a",
        "article_title": "h2.article-title",
        "article_content": "p.article-content",
        "author": ".author"
    }
    
    data = agent.extract(demo_html, selectors)
    print("\n提取结果:")
    for key, value in data.items():
        if isinstance(value, list):
            print(f"   {key}: {len(value)} 项")
            for item in value[:2]:
                print(f"      - {item}")
        else:
            print(f"   {key}: {str(value)[:60]}...")
    
    # 使用2: 提取文章
    print("\n📌 使用2: 提取完整文章")
    article = agent.extract_article(demo_html)
    print(f"   标题: {article['title']}")
    print(f"   作者: {article['author']}")
    print(f"   日期: {article['date']}")
    print(f"   内容: {article['content'][:100]}...")
    
    # 使用3: 提取所有链接
    print("\n📌 使用3: 提取页面链接")
    links = agent.extract_links(demo_html, "https://example.com")
    print(f"   共找到 {len(links)} 个链接:")
    for link in links[:5]:
        print(f"   - {link['text']}: {link['href']}")
    
    # 使用4: 模拟搜索
    print("\n📌 使用4: 模拟搜索")
    results = agent.search("人工智能", num_results=3)
    for i, r in enumerate(results, 1):
        print(f"   [{i}] {r['title']}")
        print(f"       {r['url']}")
        print(f"       {r['snippet'][:50]}...")
    
    agent.close()
    
    return agent


def demo_real_fetch():
    """
    演示真实网页抓取（如果有网络的话）
    """
    print("\n" + "="*60)
    print("🌍 真实网页抓取演示")
    print("="*60)
    
    agent = BrowserAgent(name="真实网页助手")
    
    # 尝试访问 httpbin.org（专门用于测试HTTP请求的网站）
    print("\n📌 测试请求 httpbin.org")
    result = agent.fetch_page("https://httpbin.org/html")
    
    if result["success"]:
        print(f"✅ 请求成功！")
        print(f"   状态码: {result['status_code']}")
        print(f"   内容长度: {len(result['html'])} 字符")
        
        # 提取标题
        data = agent.extract(result["html"], {"title": "title", "headings": "h2"})
        print(f"   页面标题: {data.get('title')}")
        if data.get('headings'):
            print(f"   主要内容标题:")
            for h in data['headings'][:3]:
                print(f"      - {h}")
    else:
        print(f"❌ 请求失败: {result['error']}")
    
    agent.close()


# ============================================================
# 主程序入口
# ============================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          Day 12: Browser Agent - 让Agent上网              ║
    ║                                                          ║
    ║  本程序演示如何让Agent访问网页、提取信息                  ║
    ║  使用 requests + BeautifulSoup 实现网页抓取              ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # 运行演示
    demo_http_basics()
    demo_http_headers()
    demo_beautifulsoup()
    demo_browser_agent_usage()
    demo_real_fetch()
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("""
    关键要点：
    1. requests.get() 发送HTTP请求，response.text 获取HTML
    2. BeautifulSoup(html, 'html.parser') 解析HTML
    3. soup.select('css选择器') 提取元素，支持类名、ID、标签等
    4. 记得设置User-Agent伪装成浏览器，处理编码和超时
    
    常见问题：
    - 403/418错误 → 换User-Agent或使用代理
    - JS渲染的页面 → 用Playwright/Selenium
    - 编码乱码 → response.apparent_encoding 自动检测
    
    下一节我们将学习浏览器自动化，让Agent能够"操作"网页！
    """)
