# Day 2: HTTP与API — Agent与外部世界通信

**难度:** ⭐⭐ 入门  
**状态:** ✅ 就绪  
**时间:** ~2小时  
**周:** 第一周：基础铺垫

---

## 🎯 今日目标

理解HTTP协议和RESTful API设计规范，学会用Python requests库调用外部API，为Agent调用工具打下基础。

## 🧠 为什么Agent需要HTTP/API知识？

Agent的"超能力"来自于调用外部工具：

- 搜索网页 → 调用Google/Bing API
- 发邮件 → 调用SendGrid/Mailgun API
- 执行代码 → 调用代码执行沙箱API
- 查天气 → 调用Weather API

这些全部基于HTTP协议。

## 📚 理论：HTTP协议入门

### 什么是HTTP？

HTTP（HyperText Transfer Protocol）是客户端和服务器之间的通信协议。

```
浏览器/Agent  <--HTTP请求-->  服务器/API
     |                              |
   "GET /users/1"              返回JSON数据
   "POST /users"               "{"name":"小明"}"
```

### HTTP方法

| 方法 | 用途 | 示例 |
|------|------|------|
| GET | 获取资源 | `GET /users/1` |
| POST | 创建资源 | `POST /users` |
| PUT | 更新资源 | `PUT /users/1` |
| DELETE | 删除资源 | `DELETE /users/1` |

### HTTP状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求错误 |
| 401 | 未认证 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

## 📚 理论：RESTful API

REST（Representational State Transfer）是一种API设计风格：

### URL设计规范

```
❌ 错误:  GET /getUser?id=1
✅ 正确:  GET /users/1

❌ 错误:  POST /createUser
✅ 正确:  POST /users
```

### 一个完整的REST API例子

```python
import requests

# GET - 获取资源
response = requests.get("https://api.example.com/users/1")
user = response.json()

# POST - 创建资源
new_user = {"name": "小明", "email": "xiaoming@example.com"}
response = requests.post("https://api.example.com/users", json=new_user)
created = response.json()

# PUT - 更新资源
updated = {"name": "大明"}
response = requests.put("https://api.example.com/users/1", json=updated)

# DELETE - 删除资源
response = requests.delete("https://api.example.com/users/1")
```

## 📚 理论：API认证

### API Key认证

最简单的方式：

```python
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}
response = requests.get("https://api.example.com/data", headers=headers)
```

### 环境变量管理

**永远不要硬编码API Key！**

```python
import os

# 从环境变量读取
api_key = os.environ.get("OPENAI_API_KEY")
# 或使用python-dotenv
from dotenv import load_dotenv
load_dotenv()
api_key = os.environ.get("OPENAI_API_KEY")
```

## 💻 代码：构建API调用器

今天我们构建一个通用的API调用器，为后续Agent的工具调用打基础。

```python
"""
Day 2: HTTP与API - Agent的工具调用基础
=========================================

今天我们构建一个通用的API调用器，
Agent可以用它来调用任何HTTP API。

运行:
    pip install requests
    python code.py

学到什么:
- requests库的使用
- GET/POST请求
- API响应解析
- 错误处理
- 认证Header设置
"""

import os
import time
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from urllib.parse import urljoin, quote


# ============================================
# 第一步：最简单的HTTP GET请求
# ============================================

def simple_get():
    """最简单的GET请求"""
    try:
        import requests
        # 发送GET请求
        response = requests.get("https://jsonplaceholder.typicode.com/users/1")

        # 检查状态码
        if response.status_code == 200:
            user = response.json()
            print(f"✅ 获取用户: {user['name']}")
            print(f"   邮箱: {user['email']}")
            print(f"   城市: {user['address']['city']}")
        else:
            print(f"❌ 请求失败: {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")


# ============================================
# 第二步：构建API客户端类
# ============================================

class APIClient:
    """
    通用的API客户端

    这个类封装了HTTP请求的常见操作，
    Agent可以通过它调用任何REST API。
    """

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: int = 30
    ):
        """
        初始化API客户端

        Args:
            base_url: API的基础URL
            api_key: 可选的API密钥
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key or os.environ.get("API_KEY", "")
        self.timeout = timeout
        self.session = requests.Session()

        # 设置默认headers
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

        if self.api_key:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

        print(f"✅ APIClient 初始化完成")
        print(f"   Base URL: {self.base_url}")

    def _build_url(self, endpoint: str) -> str:
        """构建完整的URL"""
        return urljoin(self.base_url + "/", endpoint.lstrip('/'))

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """
        处理API响应

        Returns:
            包含 success、data、error 的字典
        """
        try:
            if response.status_code >= 200 and response.status_code < 300:
                data = response.json() if response.content else {}
                return {
                    "success": True,
                    "data": data,
                    "status_code": response.status_code
                }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text[:200]}",
                    "status_code": response.status_code
                }
        except json.JSONDecodeError:
            return {
                "success": True,
                "data": response.text,
                "status_code": response.status_code
            }

    # ---- HTTP方法封装 ----

    def get(
        self,
        endpoint: str,
        params: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        发送GET请求

        Args:
            endpoint: API端点（如 "users/1"）
            params: URL查询参数
            headers: 额外的HTTP头

        Returns:
            API响应（统一格式）
        """
        url = self._build_url(endpoint)
        print(f"📤 GET: {url}")

        try:
            response = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.timeout
            )
            return self._handle_response(response)

        except requests.exceptions.Timeout:
            return {"success": False, "error": "请求超时"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "连接失败"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def post(
        self,
        endpoint: str,
        data: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """发送POST请求"""
        url = self._build_url(endpoint)
        print(f"📤 POST: {url}")
        print(f"   Data: {json.dumps(data, ensure_ascii=False)[:200]}...")

        try:
            response = self.session.post(
                url,
                json=data,
                headers=headers,
                timeout=self.timeout
            )
            return self._handle_response(response)

        except Exception as e:
            return {"success": False, "error": str(e)}

    def put(
        self,
        endpoint: str,
        data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """发送PUT请求"""
        url = self._build_url(endpoint)
        print(f"📤 PUT: {url}")

        try:
            response = self.session.put(
                url,
                json=data,
                timeout=self.timeout
            )
            return self._handle_response(response)

        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """发送DELETE请求"""
        url = self._build_url(endpoint)
        print(f"📤 DELETE: {url}")

        try:
            response = self.session.delete(url, timeout=self.timeout)
            return self._handle_response(response)

        except Exception as e:
            return {"success": False, "error": str(e)}


# ============================================
# 第三步：构建天气API客户端（实战）
# ============================================

class WeatherClient:
    """
    天气API客户端示例

    使用免费的天气API（wttr.in，不需要key）
    """

    def __init__(self):
        self.base_url = "https://wttr.in"
        self.client = APIClient(self.base_url)

    def get_weather(self, city: str = "Beijing") -> Dict[str, Any]:
        """
        获取城市天气

        Args:
            city: 城市名

        Returns:
            天气信息
        """
        result = self.client.get(
            f"/{quote(city)}",
            params={"format": "j1"}
        )

        if result["success"]:
            data = result["data"]
            current = data.get("current_condition", [{}])[0]

            return {
                "city": city,
                "temperature": current.get("temp_C", "N/A") + "°C",
                "condition": current.get("weatherDesc", [{}])[0].get("value", "N/A"),
                "humidity": current.get("humidity", "N/A") + "%",
                "wind": current.get("windspeedKmph", "N/A") + " km/h"
            }

        return {"error": result.get("error", "Unknown error")}


# ============================================
# 第四步：构建Todo API客户端
# ============================================

class TodoClient:
    """
    Todo API客户端

    使用JSONPlaceholder（免费测试API）
    演示完整的CRUD操作
    """

    def __init__(self):
        self.base_url = "https://jsonplaceholder.typicode.com"
        self.client = APIClient(self.base_url)

    def list_todos(self, limit: int = 5) -> List[Dict]:
        """获取TODO列表"""
        result = self.client.get("/todos", params={"_limit": limit})
        if result["success"]:
            return result["data"]
        return []

    def get_todo(self, id: int) -> Dict:
        """获取单个TODO"""
        result = self.client.get(f"/todos/{id}")
        if result["success"]:
            return result["data"]
        return {}

    def create_todo(self, title: str, completed: bool = False) -> Dict:
        """创建TODO"""
        result = self.client.post("/todos", data={
            "title": title,
            "completed": completed,
            "userId": 1
        })
        if result["success"]:
            return result["data"]
        return {}

    def update_todo(self, id: int, title: str) -> Dict:
        """更新TODO"""
        result = self.client.put(f"/todos/{id}", data={
            "title": title,
            "completed": True,
            "userId": 1
        })
        if result["success"]:
            return result["data"]
        return {}

    def delete_todo(self, id: int) -> bool:
        """删除TODO"""
        result = self.client.delete(f"/todos/{id}")
        return result.get("status_code") == 200


# ============================================
# 第五步：构建通用ToolCaller（为Agent准备）
# ============================================

class ToolCaller:
    """
    Agent的工具调用器

    统一管理API客户端，Agent通过它调用各种外部工具。
    """

    def __init__(self):
        self.tools: Dict[str, APIClient] = {}
        self.call_history: List[Dict] = []

        # 注册常用工具
        self.register_tool("weather", WeatherClient())
        self.register_tool("todo", TodoClient())

        print(f"✅ ToolCaller 初始化完成，已注册 {len(self.tools)} 个工具")

    def register_tool(self, name: str, client: Any) -> None:
        """注册一个工具"""
        self.tools[name] = client
        print(f"🔧 注册工具: {name}")

    def call(self, tool_name: str, method: str, **kwargs) -> Any:
        """
        调用工具

        Args:
            tool_name: 工具名（如 "weather"）
            method: 方法名（如 "get_weather"）
            **kwargs: 传给方法的参数

        Returns:
            工具返回结果
        """
        if tool_name not in self.tools:
            return {"error": f"工具不存在: {tool_name}"}

        tool = self.tools[tool_name]
        if not hasattr(tool, method):
            return {"error": f"方法不存在: {method}"}

        # 调用方法
        func = getattr(tool, method)
        start_time = time.time()

        try:
            result = func(**kwargs)
            elapsed = (time.time() - start_time) * 1000

            # 记录调用历史
            self.call_history.append({
                "tool": tool_name,
                "method": method,
                "args": kwargs,
                "result": result,
                "elapsed_ms": round(elapsed, 2)
            })

            print(f"✅ {tool_name}.{method}() 耗时 {elapsed:.2f}ms")
            return result

        except Exception as e:
            error_result = {"error": str(e)}
            self.call_history.append({
                "tool": tool_name,
                "method": method,
                "args": kwargs,
                "result": error_result,
                "error": True
            })
            print(f"❌ {tool_name}.{method}() 错误: {e}")
            return error_result

    def get_history(self) -> List[Dict]:
        """获取调用历史"""
        return self.call_history


# ============================================
# 🚀 演示入口
# ============================================

if __name__ == "__main__":
    print("=" * 50)
    print("🌐 Day 2: HTTP API 调用演示")
    print("=" * 50)

    # 1. 演示APIClient
    print("\n--- APIClient 演示 ---")
    client = APIClient("https://jsonplaceholder.typicode.com")
    result = client.get("/users/1")
    if result["success"]:
        print(f"✅ 用户: {result['data']['name']}")
        print(f"   邮箱: {result['data']['email']}")

    # 2. 演示WeatherClient
    print("\n--- WeatherClient 演示 ---")
    weather = WeatherClient()
    w = weather.get_weather("Shanghai")
    if "error" not in w:
        print(f"🌤️  {w['city']}: {w['temperature']}, {w['condition']}")
        print(f"   湿度: {w['humidity']}, 风速: {w['wind']}")
    else:
        print(f"❌ 错误: {w['error']}")

    # 3. 演示TodoClient
    print("\n--- TodoClient 演示 ---")
    todo = TodoClient()
    todos = todo.list_todos(3)
    for t in todos:
        status = "✅" if t["completed"] else "⬜"
        print(f"  {status} [{t['id']}] {t['title']}")

    # 创建新TODO
    new_todo = todo.create_todo("学习HTTP API", False)
    print(f"\n✅ 创建TODO: [{new_todo.get('id', 'N/A')}] {new_todo.get('title', 'N/A')}")

    # 4. 演示ToolCaller
    print("\n--- ToolCaller 演示 ---")
    caller = ToolCaller()
    print(f"\n可用工具: {list(caller.tools.keys())}")

    # 通过ToolCaller调用
    result = caller.call("weather", "get_weather", city="Beijing")
    if "error" not in result:
        print(f"\n🌤️ 北京天气: {result.get('temperature')}, {result.get('condition')}")

    # 查看调用历史
    print("\n--- 调用历史 ---")
    for h in caller.get_history():
        print(f"  {h['tool']}.{h['method']}() - {h.get('elapsed_ms', 'N/A')}ms")

    print("\n" + "=" * 50)
    print("✅ Day 2 演示完成！")
    print("=" * 50)


# ============================================
# 🐛 常见坑与解决方案
# ============================================

"""
┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑1：ConnectionError — 网络不通                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误信息：                                                        │
│    requests.exceptions.ConnectionError:                         │
│    HTTPSConnectionPool(host='api.example.com', port=443):       │
│    Max retries exceeded.                                        │
│    Connection refused.                                          │
│                                                                  │
│  原因：                                                           │
│    1. 网络不可达（防火墙、公司内网限制）                              │
│    2. 目标服务器宕机或拒绝连接                                      │
│    3. URL拼写错误（端口号写错）                                     │
│    4. DNS解析失败                                                  │
│                                                                  │
│  排查步骤：                                                        │
│    # 1. 确认URL正确性                                             │
│    print("https://api.example.com")  # 检查是否有拼写错误          │
│                                                                  │
│    # 2. 用curl测试连通性                                          │
│    curl -v https://api.example.com                               │
│                                                                  │
│    # 3. 在代码中添加详细错误信息                                    │
│    try:                                                          │
│        response = requests.get(url, timeout=10)                  │
│    except requests.exceptions.ConnectionError as e:             │
│        print(f"连接失败: {e}")                                    │
│        print(f"目标URL: {url}")  # 确认是否正确                      │
│                                                                  │
│    # 4. 检查代理设置                                               │
│    # 公司网络可能需要代理                                           │
│    proxies = {                                                   │
│        "http": "http://proxy.company.com:8080",                  │
│        "https": "http://proxy.company.com:8080"                  │
│    }                                                             │
│    response = requests.get(url, proxies=proxies)                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑2：401 Unauthorized — API认证失败                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误信息：                                                        │
│    {                                                             │
│      "error": {                                                 │
│        "message": "Incorrect API key provided",                 │
│        "type": "invalid_request_error",                         │
│        "code": "invalid_api_key"                                │
│      }                                                           │
│    }                                                             │
│    HTTP 401 Unauthorized                                        │
│                                                                  │
│  常见原因：                                                        │
│    1. API Key写错了（最常见！）                                     │
│    2. API Key过期了                                               │
│    3. API Key没有该接口的权限                                       │
│    4. 请求头格式错误                                               │
│                                                                  │
│  解决步骤：                                                        │
│    # 1. 确认API Key正确                                           │
│    print(f"使用的API Key: {api_key[:8]}...")  # 只打印前8位         │
│                                                                  │
│    # 2. 检查环境变量                                              │
│    import os                                                     │
│    api_key = os.environ.get("OPENAI_API_KEY")                   │
│    if not api_key:                                               │
│        print("❌ OPENAI_API_KEY未设置")                             │
│                                                                  │
│    # 3. 确认Header格式正确                                        │
│    headers = {                                                   │
│        "Authorization": f"Bearer {api_key}",  # 注意是Bearer      │
│        "Content-Type": "application/json"                        │
│    }                                                             │
│                                                                  │
│    # 4. 检查是否在代码中硬编码了错误的Key（不要这样做！）              │
│    # api_key = "sk-xxxxx"  # ❌ 不要硬编码                         │
│    # ✅ 从环境变量读取                                             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑3：429 Rate Limit — 请求过于频繁                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误信息：                                                        │
│    {                                                             │
│      "error": {                                                 │
│        "message": "Too many requests in 1 minute...",            │
│        "type": "requests_error",                                │
│        "code": "rate_limit_exceeded"                            │
│      }                                                           │
│    }                                                             │
│    HTTP 429 Too Many Requests                                    │
│                                                                  │
│  原因：API提供商限制了你的请求频率。                                  │
│  不同API限制不同：                                                  │
│    - OpenAI: 60 requests/minute (GPT-3.5)                       │
│    - OpenAI: 5000 tokens/minute (根据模型)                        │
│    - 其他API: 各不相同                                             │
│                                                                  │
│  解决策略：                                                        │
│    # 1. 添加请求间隔（最简单）                                      │
│    import time                                                   │
│    import random                                                 │
│                                                                  │
│    for item in items:                                            │
│        result = call_api(item)                                  │
│        time.sleep(random.uniform(1, 3))  # 1-3秒随机间隔          │
│                                                                  │
│    # 2. 实现指数退避重试                                           │
│    def call_with_retry(url, max_retries=3):                     │
│        for attempt in range(max_retries):                        │
│            try:                                                  │
│                response = requests.get(url)                     │
│                if response.status_code != 429:                  │
│                    return response                              │
│            except Exception as e:                                │
│                print(f"请求失败: {e}")                            │
│                                                                  │
│            wait_time = 2 ** attempt  # 1, 2, 4, 8... 秒          │
│            print(f"等待 {wait_time} 秒后重试...")                  │
│            time.sleep(wait_time)                                 │
│                                                                  │
│        raise Exception("达到最大重试次数")                          │
│                                                                  │
│    # 3. 检查响应头中的Rate Limit信息                                │
│    response = requests.get(url)                                 │
│    print(f"X-RateLimit-Limit: {response.headers.get('X-RateLimit-Limit')}")      │
│    print(f"X-RateLimit-Remaining: {response.headers.get('X-RateLimit-Remaining')}")  │
│                                                                  │
│    # 4. 申请更高的Rate Limit（如果你是付费用户）                     │
│    # OpenAI可以在 dashboard 设置更高的RPM                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑4：Timeout — API响应超时                                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误信息：                                                        │
│    requests.exceptions.Timeout:                                 │
│    HTTPConnectionPool(host='api.example.com', port=443):        │
│    Read timed out. (read timeout=30)                             │
│                                                                  │
│  原因：                                                           │
│    1. API服务器响应太慢（网络问题或服务器负载高）                     │
│    2. 请求太复杂（数据量太大）                                       │
│    3. timeout设置太短                                             │
│                                                                  │
│  解决策略：                                                        │
│    # 1. 增加timeout时间                                           │
│    response = requests.get(url, timeout=60)  # 60秒              │
│                                                                  │
│    # 2. 分别设置connect timeout和read timeout                     │
│    response = requests.get(                                     │
│        url,                                                     │
│        timeout=(10, 60)  # (连接超时, 读取超时)                   │
│    )                                                             │
│                                                                  │
│    # 3. 使用Session复用连接（可能加快后续请求）                      │
│    session = requests.Session()                                 │
│    session.headers.update({"Authorization": f"Bearer {api_key}"})  │
│    for url in urls:                                              │
│        response = session.get(url, timeout=30)                 │
│                                                                  │
│    # 4. 添加超时处理的优雅降级                                      │
│    try:                                                          │
│        response = requests.get(url, timeout=30)                 │
│    except requests.exceptions.Timeout:                          │
│        print("请求超时，返回缓存数据或友好提示")                     │
│        return {"error": "请求超时，请稍后重试"}                    │
│                                                                  │
│  建议timeout值：                                                   │
│    - 简单API调用：30秒                                             │
│    - 需要计算的API（LLM）：60-120秒                                 │
│    - 文件上传/下载：更长，根据文件大小调整                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑5：响应结构不符合预期 — 没有检查response.json()的返回值         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误代码（危险！）：                                                │
│    response = requests.get(url)                                 │
│    data = response.json()  # ❌ 假设必有返回值                      │
│    print(data["result"]["value"])  # 可能KeyError                 │
│                                                                  │
│  原因：API可能返回错误响应（如 {"error": "invalid request"}），       │
│  但HTTP状态码仍然是200。                                           │
│  调用 .json() 后得到的是错误信息字典，不是预期的数据字典。            │
│                                                                  │
│  安全写法：                                                        │
│    response = requests.get(url)                                 │
│                                                                  │
│    # 先检查HTTP状态码                                             │
│    if response.status_code != 200:                              │
│        print(f"HTTP错误: {response.status_code}")                 │
│        print(f"响应内容: {response.text}")                         │
│        return None                                              │
│                                                                  │
│    # 再检查业务逻辑是否成功                                         │
│    data = response.json()                                       │
│    if "error" in data:                                           │
│        print(f"API错误: {data['error']}")                         │
│        return None                                              │
│                                                                  │
│    # 最后才使用数据                                                │
│    return data["result"]["value"]                               │
│                                                                  │
│  更优雅的方式：封装到APIClient类中（见今日代码）                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  🐛 坑6：环境变量未设置 — 上线后API Key读取不到                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  错误场景：                                                        │
│    本地运行正常，部署到Railway后Bot不工作了                         │
│    日志显示: KeyError: 'OPENAI_API_KEY'                           │
│                                                                  │
│  原因：                                                           │
│    本地: export OPENAI_API_KEY=sk-xxxxx  ✅ 已设置                 │
│    Railway: 环境变量未配置  ❌                                      │
│                                                                  │
│  解决：                                                           │
│    1. Railway控制台 → Variables → 添加环境变量                      │
│       OPENAI_API_KEY = sk-xxxxx                                  │
│                                                                  │
│    2. 或者创建 .env 文件（不要提交到GitHub！）                       │
│       .env:                                                         │
│         OPENAI_API_KEY=sk-xxxxx                                   │
│                                                                  │
│       railway.json:                                              │
│         {                                                         │
│           "environment": "production",                           │
│           "envVariables": {}  // 不要把Key写在这里！              │
│         }                                                         │
│                                                                  │
│    3. 安全的做法：用Railway的加密环境变量                            │
│       Railway会自动加密存储的环境变量，不会在日志中显示               │
│                                                                  │
│    4. 代码中加检查：                                                │
│       api_key = os.environ.get("OPENAI_API_KEY")                 │
│       if not api_key:                                            │
│           raise RuntimeError("OPENAI_API_KEY环境变量未设置")       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
"""
