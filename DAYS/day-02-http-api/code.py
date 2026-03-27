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

try:
    import requests
except ImportError:
    print("需要安装requests: pip install requests")
    exit(1)


# ============================================
# 第一步：最简单的HTTP GET请求
# ============================================

def simple_get():
    """最简单的GET请求"""
    try:
        response = requests.get("https://jsonplaceholder.typicode.com/users/1")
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
    """通用的API客户端，Agent可以通过它调用任何REST API。"""

    def __init__(self, base_url: str, api_key: Optional[str] = None, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key or os.environ.get("API_KEY", "")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        if self.api_key:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"
        print(f"✅ APIClient 初始化: {self.base_url}")

    def _build_url(self, endpoint: str) -> str:
        return urljoin(self.base_url + "/", endpoint.lstrip('/'))

    def _handle_response(self, response) -> Dict[str, Any]:
        try:
            if 200 <= response.status_code < 300:
                data = response.json() if response.content else {}
                return {"success": True, "data": data, "status_code": response.status_code}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}: {response.text[:200]}", "status_code": response.status_code}
        except json.JSONDecodeError:
            return {"success": True, "data": response.text, "status_code": response.status_code}

    def get(self, endpoint: str, params: Optional[Dict] = None, headers: Optional[Dict] = None) -> Dict[str, Any]:
        url = self._build_url(endpoint)
        print(f"📤 GET: {url}")
        try:
            response = self.session.get(url, params=params, headers=headers, timeout=self.timeout)
            return self._handle_response(response)
        except requests.exceptions.Timeout:
            return {"success": False, "error": "请求超时"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "连接失败"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def post(self, endpoint: str, data: Optional[Dict] = None, headers: Optional[Dict] = None) -> Dict[str, Any]:
        url = self._build_url(endpoint)
        print(f"📤 POST: {url}")
        try:
            response = self.session.post(url, json=data, headers=headers, timeout=self.timeout)
            return self._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}

    def put(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        url = self._build_url(endpoint)
        print(f"📤 PUT: {url}")
        try:
            response = self.session.put(url, json=data, timeout=self.timeout)
            return self._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete(self, endpoint: str) -> Dict[str, Any]:
        url = self._build_url(endpoint)
        print(f"📤 DELETE: {url}")
        try:
            response = self.session.delete(url, timeout=self.timeout)
            return self._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}


# ============================================
# 第三步：天气API客户端
# ============================================

class WeatherClient:
    """天气API客户端，使用wttr.in（免费无需key）"""

    def __init__(self):
        self.base_url = "https://wttr.in"
        self.client = APIClient(self.base_url)

    def get_weather(self, city: str = "Beijing") -> Dict[str, Any]:
        result = self.client.get(f"/{quote(city)}", params={"format": "j1"})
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
# 第四步：Todo API客户端
# ============================================

class TodoClient:
    """Todo API客户端，使用JSONPlaceholder"""

    def __init__(self):
        self.base_url = "https://jsonplaceholder.typicode.com"
        self.client = APIClient(self.base_url)

    def list_todos(self, limit: int = 5) -> List[Dict]:
        result = self.client.get("/todos", params={"_limit": limit})
        if result["success"]:
            return result["data"]
        return []

    def get_todo(self, id: int) -> Dict:
        result = self.client.get(f"/todos/{id}")
        if result["success"]:
            return result["data"]
        return {}

    def create_todo(self, title: str, completed: bool = False) -> Dict:
        result = self.client.post("/todos", data={"title": title, "completed": completed, "userId": 1})
        if result["success"]:
            return result["data"]
        return {}

    def update_todo(self, id: int, title: str) -> Dict:
        result = self.client.put(f"/todos/{id}", data={"title": title, "completed": True, "userId": 1})
        if result["success"]:
            return result["data"]
        return {}

    def delete_todo(self, id: int) -> bool:
        result = self.client.delete(f"/todos/{id}")
        return result.get("status_code") == 200


# ============================================
# 第五步：Agent工具调用器
# ============================================

class ToolCaller:
    """Agent的工具调用器，统一管理外部API调用"""

    def __init__(self):
        self.tools: Dict[str, Any] = {}
        self.call_history: List[Dict] = []
        self.register_tool("weather", WeatherClient())
        self.register_tool("todo", TodoClient())
        print(f"✅ ToolCaller 已注册 {len(self.tools)} 个工具")

    def register_tool(self, name: str, client: Any) -> None:
        self.tools[name] = client
        print(f"🔧 注册工具: {name}")

    def call(self, tool_name: str, method: str, **kwargs) -> Any:
        if tool_name not in self.tools:
            return {"error": f"工具不存在: {tool_name}"}
        tool = self.tools[tool_name]
        if not hasattr(tool, method):
            return {"error": f"方法不存在: {method}"}
        func = getattr(tool, method)
        start_time = time.time()
        try:
            result = func(**kwargs)
            elapsed = (time.time() - start_time) * 1000
            self.call_history.append({"tool": tool_name, "method": method, "args": kwargs, "result": result, "elapsed_ms": round(elapsed, 2)})
            print(f"✅ {tool_name}.{method}() 耗时 {elapsed:.2f}ms")
            return result
        except Exception as e:
            error_result = {"error": str(e)}
            self.call_history.append({"tool": tool_name, "method": method, "args": kwargs, "result": error_result, "error": True})
            print(f"❌ {tool_name}.{method}() 错误: {e}")
            return error_result

    def get_history(self) -> List[Dict]:
        return self.call_history


# ============================================
# 🚀 演示入口
# ============================================

if __name__ == "__main__":
    print("=" * 50)
    print("🌐 Day 2: HTTP API 调用演示")
    print("=" * 50)

    # APIClient演示
    print("\n--- APIClient 演示 ---")
    client = APIClient("https://jsonplaceholder.typicode.com")
    result = client.get("/users/1")
    if result["success"]:
        print(f"✅ 用户: {result['data']['name']} | {result['data']['email']}")

    # WeatherClient演示
    print("\n--- WeatherClient 演示 ---")
    weather = WeatherClient()
    w = weather.get_weather("Shanghai")
    if "error" not in w:
        print(f"🌤️ {w['city']}: {w['temperature']}, {w['condition']}")

    # TodoClient演示
    print("\n--- TodoClient 演示 ---")
    todo = TodoClient()
    todos = todo.list_todos(3)
    for t in todos:
        status = "✅" if t["completed"] else "⬜"
        print(f"  {status} [{t['id']}] {t['title']}")

    new_todo = todo.create_todo("学习HTTP API", False)
    print(f"\n✅ 创建TODO: [{new_todo.get('id', 'N/A')}] {new_todo.get('title', 'N/A')}")

    # ToolCaller演示
    print("\n--- ToolCaller 演示 ---")
    caller = ToolCaller()
    result = caller.call("weather", "get_weather", city="Beijing")
    if "error" not in result:
        print(f"\n🌤️ 北京天气: {result.get('temperature')}, {result.get('condition')}")

    print("\n--- 调用历史 ---")
    for h in caller.get_history():
        print(f"  {h['tool']}.{h['method']}() - {h.get('elapsed_ms', 'N/A')}ms")

    print("\n" + "=" * 50)
    print("✅ Day 2 演示完成！")
    print("=" * 50)
