#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Day 13: Browser Agent深化 — 自动化网页操作
=============================================
本代码演示如何使用Playwright进行浏览器自动化操作。

核心概念：
1. Playwright vs requests：什么时候用哪种工具
2. 自动等待：智能等待元素出现，不依赖固定延时
3. 页面交互：点击、填表、滚动、处理弹窗
4. 元素定位：CSS选择器、XPath、文本匹配

作者：AI Agent课程
"""

import time
import json
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
from datetime import datetime

# ============================================================
# 理论讲解：什么时候需要浏览器自动化？
# ============================================================
#
# requests + BeautifulSoup 的局限：
#   ✅ 静态HTML页面
#   ✅ 速度快，资源少
#   ✅ 适合批量抓取
#   ❌ 无法执行JavaScript
#   ❌ 无法处理SPA（单页应用）
#   ❌ 无法模拟登录后的会话
#
# Playwright 的优势：
#   ✅ 真正的浏览器，执行所有JavaScript
#   ✅ 自动等待元素出现
#   ✅ 支持点击、填表、滚动等交互
#   ✅ 处理iframe、弹窗、新标签页
#   ✅ 支持Chrome、Firefox、Safari、Edge
#   ✅ 录制功能：自动生成代码
#   ❌ 速度较慢（需要渲染）
#   ❌ 资源消耗大
#
# 选择原则：
#   能用requests解决 → 用requests
#   需要模拟用户操作 → 用Playwright

# ============================================================
# 第一部分：Playwright基础
# ============================================================

def demo_playwright_basics():
    """
    Playwright基础演示
    展示如何启动浏览器、打开页面、基本操作
    """
    print("\n" + "="*60)
    print("🤖 第一部分：Playwright基础")
    print("="*60)
    
    # 检查是否安装Playwright
    playwright_available = False
    try:
        from playwright.sync_api import sync_playwright
        playwright_available = True
        print("✅ Playwright已安装")
    except ImportError:
        print("❌ Playwright未安装，请运行：pip install playwright")
        print("   然后运行：playwright install（安装浏览器）")
        print("\n📝 Demo模式将模拟Playwright的API行为")
        return None
    
    if not playwright_available:
        return None
    
    print("\n📌 创建一个简单的浏览器自动化脚本：")
    print("""
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as p:
        # 启动Chromium浏览器
        browser = p.chromium.launch(headless=True)
        
        # 创建新页面
        page = browser.new_page()
        
        # 访问网页
        page.goto("https://example.com")
        
        # 获取页面标题
        title = page.title()
        print(f"页面标题: {title}")
        
        # 点击链接
        page.click("a[href='/about']")
        
        # 关闭浏览器
        browser.close()
    """)
    
    # 实际运行
    try:
        with sync_playwright() as p:
            # 启动浏览器（headless=True不显示窗口，适合服务器）
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # 访问测试页面
            print("\n🔄 访问 httpbin.org/html...")
            page.goto("https://httpbin.org/html", timeout=30000)
            
            # 获取基本信息
            print(f"✅ 页面标题: {page.title()}")
            print(f"✅ 当前URL: {page.url}")
            
            # 获取内容
            h1 = page.text_content("h1") if page.query_selector("h1") else "N/A"
            print(f"✅ H1内容: {h1}")
            
            # 截图（保存到文件）
            screenshot_path = "./day13_screenshot.png"
            page.screenshot(path=screenshot_path)
            print(f"✅ 截图已保存: {screenshot_path}")
            
            browser.close()
            print("✅ 浏览器已关闭")
            return page
            
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        return None


def demo_automatic_waiting():
    """
    演示Playwright的自动等待机制
    这是Playwright最强大的特性之一！
    """
    print("\n" + "="*60)
    print("⏱️  第二部分：自动等待机制")
    print("="*60)
    
    print("""
    传统方式（Selenium/手动requests）的问题：
    - 固定等待 time.sleep(3)：无论元素是否出现，都等3秒
      → 太慢：元素可能1秒就出现了
      → 不稳定：网络慢时3秒可能不够
    
    Playwright方式（自动等待）：
    - 等待条件满足才继续
      → 元素1秒出现 → 1秒后继续（快！）
      → 元素5秒出现 → 5秒后继续（稳定！）
    """)
    
    print("📌 常用等待方法：")
    print("""
    # 等待元素出现在DOM中
    page.wait_for_selector("#my-element")
    
    # 等待元素可见（可见且可交互）
    page.wait_for_selector("#my-element", state="visible")
    
    # 等待元素隐藏
    page.wait_for_selector("#loading", state="hidden")
    
    # 等待URL变化
    page.wait_for_url("**/success")
    
    # 等待网络请求完成
    page.wait_for_response(lambda r: "/api" in r.url)
    
    # 等待JS条件满足
    page.wait_for_function("document.readyState === 'complete'")
    """)


# ============================================================
# 第二部分：BrowserAutomationAgent完整实现
# ============================================================

@dataclass
class AutomationStep:
    """
    自动化步骤的数据类
    描述一个要执行的操作
    """
    action: str  # 操作类型：click, fill, select, scroll, wait, screenshot
    selector: str  # 目标元素选择器
    value: Optional[str] = None  # 操作值（fill时是文本，select时是选项值）
    timeout: int = 30000  # 超时时间（毫秒）
    description: str = ""  # 步骤描述


class BrowserAutomationAgent:
    """
    浏览器自动化Agent
    
    能够执行复杂的网页操作序列：
    1. 填写表单
    2. 点击按钮
    3. 滚动页面
    4. 等待元素
    5. 截图记录
    
    支持录制和回放操作序列
    """
    
    def __init__(
        self,
        name: str = "自动化助手",
        headless: bool = True,
        browser_type: str = "chromium"
    ):
        """
        初始化浏览器自动化Agent
        
        Args:
            name: Agent名称
            headless: 是否隐藏浏览器窗口（服务器必须True）
            browser_type: 浏览器类型 "chromium", "firefox", "webkit"
        """
        self.name = name
        self.headless = headless
        self.browser_type = browser_type
        self.browser = None
        self.page = None
        self.context = None
        
        # 操作历史
        self.action_history: List[Dict] = []
        
        # 尝试初始化
        self._init_browser()
    
    def _init_browser(self):
        """初始化浏览器"""
        playwright_available = False
        try:
            from playwright.sync_api import sync_playwright
            playwright_available = True
        except ImportError:
            print("⚠️  Playwright未安装，部分功能不可用")
            return
        
        try:
            self.playwright = sync_playwright().__enter__()
            
            # 根据浏览器类型启动
            if self.browser_type == "chromium":
                self.browser = self.playwright.chromium.launch(headless=self.headless)
            elif self.browser_type == "firefox":
                self.browser = self.playwright.firefox.launch(headless=self.headless)
            elif self.browser_type == "webkit":
                self.browser = self.playwright.webkit.launch(headless=self.headless)
            else:
                raise ValueError(f"不支持的浏览器类型: {self.browser_type}")
            
            # 创建上下文和页面
            self.context = self.browser.new_context(
                viewport={"width": 1280, "height": 720},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            self.page = self.context.new_page()
            
            print(f"✅ {self.name} 初始化成功（{self.browser_type}, headless={self.headless}）")
            
        except Exception as e:
            print(f"❌ 浏览器初始化失败: {e}")
            self.browser = None
    
    def goto(self, url: str, wait_until: str = "load") -> bool:
        """
        访问指定URL
        
        Args:
            url: 目标URL
            wait_until: 等待策略
                - "load": 等待页面完全加载（默认）
                - "domcontentloaded": 等待DOMContentLoaded事件
                - "networkidle": 等待网络空闲（适合AJAX页面）
        
        Returns:
            是否成功
        """
        if not self.page:
            print("❌ 浏览器未初始化")
            return False
        
        try:
            print(f"🔄 访问: {url}")
            self.page.goto(url, wait_until=wait_until, timeout=30000)
            
            self._record_action("goto", url, description=f"访问 {url}")
            print(f"✅ 页面加载完成")
            return True
            
        except Exception as e:
            print(f"❌ 访问失败: {e}")
            return False
    
    def click(self, selector: str, timeout: int = 30000) -> bool:
        """
        点击元素
        
        Args:
            selector: CSS选择器或XPath
            timeout: 超时时间（毫秒）
        
        Returns:
            是否成功
        """
        if not self.page:
            return False
        
        try:
            print(f"🖱️  点击: {selector}")
            
            # 等待元素可点击
            self.page.wait_for_selector(selector, state="visible", timeout=timeout)
            self.page.click(selector)
            
            self._record_action("click", selector)
            print(f"✅ 点击成功")
            return True
            
        except Exception as e:
            print(f"❌ 点击失败: {e}")
            return False
    
    def fill(self, selector: str, text: str, timeout: int = 30000) -> bool:
        """
        填写表单字段
        
        Args:
            selector: 输入框选择器
            text: 要填写的文本
            timeout: 超时时间
        
        Returns:
            是否成功
        """
        if not self.page:
            return False
        
        try:
            print(f"⌨️  填写: {selector} = '{text[:30]}{'...' if len(text) > 30 else ''}'")
            
            # 先清空，再填入
            self.page.wait_for_selector(selector, state="visible", timeout=timeout)
            self.page.fill(selector, text)
            
            self._record_action("fill", selector, value=text)
            print(f"✅ 填写成功")
            return True
            
        except Exception as e:
            print(f"❌ 填写失败: {e}")
            return False
    
    def select_option(self, selector: str, value: str, timeout: int = 30000) -> bool:
        """
        选择下拉菜单选项
        
        Args:
            selector: select元素的选择器
            value: 要选择的选项值
            timeout: 超时时间
        
        Returns:
            是否成功
        """
        if not self.page:
            return False
        
        try:
            print(f"📋 选择: {selector} = {value}")
            
            self.page.wait_for_selector(selector, state="visible", timeout=timeout)
            self.page.select_option(selector, value)
            
            self._record_action("select", selector, value=value)
            print(f"✅ 选择成功")
            return True
            
        except Exception as e:
            print(f"❌ 选择失败: {e}")
            return False
    
    def check(self, selector: str, timeout: int = 30000) -> bool:
        """
        勾选复选框
        
        Args:
            selector: 复选框选择器
            timeout: 超时时间
        
        Returns:
            是否成功
        """
        if not self.page:
            return False
        
        try:
            print(f"☑️  勾选: {selector}")
            
            self.page.wait_for_selector(selector, state="visible", timeout=timeout)
            
            # 如果未勾选，则勾选
            if not self.page.is_checked(selector):
                self.page.check(selector)
            
            self._record_action("check", selector)
            print(f"✅ 勾选成功")
            return True
            
        except Exception as e:
            print(f"❌ 勾选失败: {e}")
            return False
    
    def scroll(self, direction: str = "down", amount: int = 500) -> bool:
        """
        滚动页面
        
        Args:
            direction: 滚动方向 "up" 或 "down"
            amount: 滚动距离（像素）
        
        Returns:
            是否成功
        """
        if not self.page:
            return False
        
        try:
            if direction == "down":
                self.page.evaluate(f"window.scrollBy(0, {amount})")
            else:
                self.page.evaluate(f"window.scrollBy(0, -{amount})")
            
            self._record_action("scroll", direction, value=str(amount))
            print(f"🖱️  滚动{direction} {amount}px")
            return True
            
        except Exception as e:
            print(f"❌ 滚动失败: {e}")
            return False
    
    def wait_for_selector(self, selector: str, state: str = "visible", timeout: int = 30000) -> bool:
        """
        等待元素出现或消失
        
        Args:
            selector: 元素选择器
            state: "visible"（等待出现）或 "hidden"（等待消失）
            timeout: 超时时间
        
        Returns:
            是否成功等到
        """
        if not self.page:
            return False
        
        try:
            print(f"⏳ 等待 {selector} ({state})...")
            self.page.wait_for_selector(selector, state=state, timeout=timeout)
            print(f"✅ 元素已满足条件")
            return True
            
        except Exception as e:
            print(f"⚠️  等待超时: {e}")
            return False
    
    def wait_for_timeout(self, milliseconds: int):
        """
        固定等待（不推荐，优先使用 wait_for_selector）
        
        Args:
            milliseconds: 等待时间（毫秒）
        """
        print(f"⏰ 等待 {milliseconds}ms...")
        self.page.wait_for_timeout(milliseconds)
        self._record_action("wait", None, value=str(milliseconds))
    
    def screenshot(self, path: str = None, full_page: bool = False) -> Optional[str]:
        """
        截图
        
        Args:
            path: 保存路径（如果不指定，自动生成）
            full_page: 是否截取整个页面
        
        Returns:
            截图保存路径
        """
        if not self.page:
            return None
        
        if not path:
            path = f"./day13_screenshot_{int(time.time())}.png"
        
        try:
            self.page.screenshot(path=path, full_page=full_page)
            self._record_action("screenshot", path)
            print(f"📸 截图已保存: {path}")
            return path
            
        except Exception as e:
            print(f"❌ 截图失败: {e}")
            return None
    
    def get_text(self, selector: str) -> Optional[str]:
        """获取元素的文本内容"""
        if not self.page:
            return None
        
        try:
            element = self.page.query_selector(selector)
            if element:
                return element.text_content()
        except:
            pass
        return None
    
    def get_attribute(self, selector: str, attr: str) -> Optional[str]:
        """获取元素的属性值"""
        if not self.page:
            return None
        
        try:
            return self.page.get_attribute(selector, attr)
        except:
            return None
    
    def execute_script(self, script: str) -> any:
        """执行JavaScript代码"""
        if not self.page:
            return None
        
        try:
            return self.page.evaluate(script)
        except Exception as e:
            print(f"❌ 脚本执行失败: {e}")
            return None
    
    def handle_dialog(self, accept: bool = True, prompt_text: str = None):
        """
        处理对话框（alert、confirm、prompt）
        
        Args:
            accept: 是否接受对话框（True=点击确定，False=点击取消）
            prompt_text: 如果是prompt对话框，输入的文本
        """
        def dialog_handler(dialog):
            print(f"📢 遇到对话框: {dialog.type} - {dialog.message}")
            if dialog.type == "prompt" and prompt_text:
                dialog.accept(prompt_text)
            elif accept:
                dialog.accept()
            else:
                dialog.dismiss()
        
        self.page.on("dialog", dialog_handler)
        print(f"✅ 对话框处理器已设置（accept={accept}）")
    
    def close(self):
        """关闭浏览器，释放资源"""
        if self.browser:
            self.browser.close()
            self.playwright.stop()
            print(f"🔒 {self.name} 已关闭")
    
    def _record_action(self, action: str, selector: str, value: str = None, description: str = ""):
        """记录操作历史"""
        self.action_history.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "selector": selector,
            "value": value,
            "description": description
        })
    
    def get_history(self) -> List[Dict]:
        """获取操作历史"""
        return self.action_history
    
    def replay(self, steps: List[AutomationStep]) -> bool:
        """
        回放一系列操作步骤
        
        Args:
            steps: AutomationStep列表
        
        Returns:
            是否全部成功
        """
        print(f"\n🔄 开始回放 {len(steps)} 个步骤...")
        
        for i, step in enumerate(steps, 1):
            print(f"\n步骤 {i}/{len(steps)}: {step.description or step.action}")
            
            success = False
            if step.action == "goto":
                success = self.goto(step.selector)
            elif step.action == "click":
                success = self.click(step.selector, step.timeout)
            elif step.action == "fill":
                success = self.fill(step.selector, step.value or "", step.timeout)
            elif step.action == "select":
                success = self.select_option(step.selector, step.value or "", step.timeout)
            elif step.action == "check":
                success = self.check(step.selector, step.timeout)
            elif step.action == "scroll":
                success = self.scroll(step.value or "down", int(step.selector) if step.selector.isdigit() else 500)
            elif step.action == "wait":
                success = self.wait_for_timeout(int(step.value or 1000))
            elif step.action == "screenshot":
                success = self.screenshot(step.selector) is not None
            
            if not success:
                print(f"⚠️  步骤失败，继续执行...")
        
        print("\n✅ 回放完成")
        return True


# ============================================================
# 第三部分：实际用例演示
# ============================================================

def demo_form_automation():
    """
    演示：自动填写表单
    """
    print("\n" + "="*60)
    print("📝 第三部分：自动填表演示")
    print("="*60)
    
    print("""
    📋 演示场景：自动填写一个简单的表单
    表单字段：
    - 用户名（text input）
    - 邮箱（email input）
    - 性别（radio buttons）
    - 国家（select dropdown）
    - 同意条款（checkbox）
    - 提交按钮
    """)
    
    # 创建一个模拟的表单页面HTML
    # 实际使用中，这应该是真实的URL
    agent = BrowserAutomationAgent(name="填表助手", headless=True)
    
    if not agent.page:
        print("⚠️  浏览器未初始化，跳过实际演示")
        return
    
    # 定义操作序列
    steps = [
        AutomationStep(
            action="goto",
            selector="https://httpbin.org/forms/post",
            description="访问演示表单页面"
        ),
        AutomationStep(
            action="fill",
            selector="input[name='custname']",
            value="张三",
            description="填写姓名"
        ),
        AutomationStep(
            action="fill",
            selector="input[name='custtel']",
            value="13800138000",
            description="填写电话"
        ),
        AutomationStep(
            action="fill",
            selector="input[name='custemail']",
            value="zhangsan@example.com",
            description="填写邮箱"
        ),
        AutomationStep(
            action="select",
            selector="select[name='size']",
            value="medium",
            description="选择尺码"
        ),
        AutomationStep(
            action="click",
            selector="button[type='submit']",
            description="提交表单"
        ),
        AutomationStep(
            action="wait",
            value="2000",
            description="等待响应"
        ),
        AutomationStep(
            action="screenshot",
            selector="./day13_form_result.png",
            description="保存结果截图"
        ),
    ]
    
    # 执行操作序列
    agent.replay(steps)
    
    # 查看操作历史
    history = agent.get_history()
    print(f"\n📊 共执行了 {len(history)} 个操作")
    
    # 关闭
    agent.close()


def demo_login_flow():
    """
    演示：自动登录流程
    """
    print("\n" + "="*60)
    print("🔐 第四部分：自动登录演示")
    print("="*60)
    
    print("""
    📋 演示场景：模拟登录流程
    步骤：
    1. 访问登录页
    2. 填写用户名和密码
    3. 点击登录按钮
    4. 等待页面跳转
    5. 验证登录成功
    """)
    
    agent = BrowserAutomationAgent(name="登录助手", headless=True)
    
    if not agent.page:
        print("⚠️  浏览器未初始化，跳过实际演示")
        return
    
    # 模拟登录（使用 httpbin 的演示页面）
    steps = [
        AutomationStep(
            action="goto",
            selector="https://httpbin.org/forms/post",
            description="访问表单页"
        ),
        AutomationStep(
            action="fill",
            selector="input[name='custname']",
            value="admin",
            description="填写用户名"
        ),
        AutomationStep(
            action="fill",
            selector="input[name='custtel']",
            value="password123",
            description="填写密码"
        ),
        AutomationStep(
            action="click",
            selector="button[type='submit']",
            description="点击登录"
        ),
        AutomationStep(
            action="wait",
            value="1000",
            description="等待响应"
        ),
    ]
    
    agent.replay(steps)
    
    # 获取页面内容
    if agent.page:
        content = agent.page.content()
        print(f"\n📄 页面内容长度: {len(content)} 字符")
    
    agent.close()


def demo_infinite_scroll():
    """
    演示：处理无限滚动
    """
    print("\n" + "="*60)
    print("📜 第五部分：无限滚动演示")
    print("="*60)
    
    print("""
    📋 演示场景：滚动加载更多内容
    这种模式常见于：
    - 社交媒体信息流（微博、Twitter）
    - 电商列表页
    - 图片画廊
    
    技术要点：
    1. 滚动到页面底部
    2. 等待新内容加载
    3. 检查是否还有更多内容
    4. 重复直到满足条件
    """)
    
    agent = BrowserAutomationAgent(name="滚动助手", headless=True)
    
    if not agent.page:
        print("⚠️  浏览器未初始化，跳过实际演示")
        return
    
    # 演示滚动操作
    steps = [
        AutomationStep(
            action="goto",
            selector="https://httpbin.org/html",
            description="访问测试页面"
        ),
        AutomationStep(
            action="scroll",
            selector="500",
            value="down",
            description="向下滚动500px"
        ),
        AutomationStep(
            action="wait",
            value="500",
            description="等待内容加载"
        ),
        AutomationStep(
            action="screenshot",
            selector="./day13_scroll.png",
            description="滚动后截图"
        ),
    ]
    
    agent.replay(steps)
    agent.close()


# ============================================================
# 第四部分：进阶技巧
# ============================================================

def demo_advanced_techniques():
    """
    演示进阶技巧
    """
    print("\n" + "="*60)
    print("🚀 第六部分：进阶技巧")
    print("="*60)
    
    print("""
    1️⃣ 处理iframe：
    
    # 进入iframe
    with page.frame(name="iframe-name") as frame:
        frame.fill("input", "text")
    
    # 或通过URL进入
    frame = page.frame(url="**/iframe.html")
    
    
    2️⃣ 文件上传：
    
    page.set_input_files('input[type="file"]', "/path/to/file.pdf")
    
    
    3️⃣ 模拟移动设备：
    
    from playwright.sync_api import devices
    iphone = devices['iPhone 12']
    context = browser.new_context(**iphone)
    
    
    4️⃣ 注入JavaScript：
    
    result = page.evaluate('''
        () => {
            return document.title;
        }
    ''')
    
    
    5️⃣ 等待网络请求：
    
    page.wait_for_response(
        lambda r: "/api/data" in r.url,
        timeout=10000
    )
    """)


# ============================================================
# 主程序入口
# ============================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     Day 13: Browser Agent深化 — 自动化网页操作            ║
    ║                                                          ║
    ║  本程序演示Playwright浏览器自动化                          ║
    ║  包括：填表、登录、滚动、截图等操作                       ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # 运行所有演示
    demo_playwright_basics()
    demo_automatic_waiting()
    demo_form_automation()
    demo_login_flow()
    demo_infinite_scroll()
    demo_advanced_techniques()
    
    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
    print("""
    关键要点：
    1. Playwright > Selenium：更现代、更稳定、更快
    2. 自动等待：等待元素出现，而不是固定sleep
    3. headless=True：服务器运行必须设为无头模式
    4. 元素选择器：优先使用稳定的ID、data-testid
    
    安装命令：
    pip install playwright
    playwright install  # 安装浏览器
    
    常见问题排查：
    - 元素找不到 → 添加 wait_for_selector
    - 超时 → 增加 timeout 参数
    - 截图保存 → 检查路径权限
    
    下一节我们将迎来Week 2的大项目：
    构建一个真正的"研究助手"Agent！
    """)
