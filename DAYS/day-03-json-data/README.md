# Day 3: JSON与数据处理 — Agent的思考语言

**难度:** ⭐⭐ 入门  
**状态:** ✅ 就绪  
**时间:** ~2小时  
**周:** 第一周：基础铺垫

---

## 🎯 今日目标

掌握JSON数据格式和Python数据处理技巧，为Agent的结构化数据传递打基础。

## 🧠 为什么Agent需要JSON？

Agent的"思考"靠数据传递：
- 工具调用参数 → JSON
- API响应 → JSON
- 记忆存储 → JSON
- Agent间通信 → JSON

## 📚 理论：JSON结构

### JSON数据类型

```json
{
    "name": "小明",
    "age": 25,
    "is_student": false,
    "scores": [95, 88, 92],
    "address": {
        "city": "北京",
        "zip": "100000"
    },
    "nullable": null
}
```

### Python与JSON互转

```python
import json

# Python对象 → JSON字符串
data = {"name": "小明", "age": 25}
json_str = json.dumps(data, ensure_ascii=False)

# JSON字符串 → Python对象
parsed = json.loads(json_str)

# 读写JSON文件
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
```

## 💻 代码

```python
"""
Day 3: JSON与数据处理
=====================

学习JSON解析、验证和Agent数据结构设计。

运行:
    python code.py
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict, field


# ============================================
# 第一步：JSON基础操作
# ============================================

def json_basics():
    """JSON与Python互转"""
    # Python dict → JSON
    data = {"name": "小明", "age": 25, "scores": [95, 88, 92]}
    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    print("JSON字符串:")
    print(json_str)

    # JSON → Python dict
    parsed = json.loads(json_str)
    print(f"\n解析后: {parsed['name']}, 年龄 {parsed['age']}")


# ============================================
# 第二步：JSON Schema验证
# ============================================

def validate_json(data: Dict, required_fields: List[str]) -> bool:
    """简单JSON验证"""
    for field in required_fields:
        if field not in data:
            print(f"❌ 缺少字段: {field}")
            return False
    print("✅ JSON验证通过")
    return True


# ============================================
# 第三步：Agent消息结构
# ============================================

@dataclass
class AgentMessage:
    """Agent的消息结构——所有对话都用这个格式"""
    role: str          # system/user/assistant/tool
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> 'AgentMessage':
        data = json.loads(json_str)
        return cls(**data)


# ============================================
# 第四步：工具调用结构（Agent核心）
# ============================================

@dataclass
class ToolCall:
    """工具调用的标准格式"""
    id: str
    name: str
    arguments: Dict[str, Any]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> 'ToolCall':
        return cls(**json.loads(json_str))


@dataclass
class ToolResult:
    """工具执行结果"""
    call_id: str
    result: Any
    success: bool = True
    error: Optional[str] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


# ============================================
# 第五步：完整示例
# ============================================

class AgentMemory:
    """Agent记忆——用JSON持久化"""

    def __init__(self):
        self.messages: List[Dict] = []

    def add_message(self, role: str, content: str) -> None:
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def save(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)
        print(f"✅ 已保存 {len(self.messages)} 条记忆到 {filepath}")

    def load(self, filepath: str) -> None:
        with open(filepath, "r", encoding="utf-8") as f:
            self.messages = json.load(f)
        print(f"✅ 已加载 {len(self.messages)} 条记忆")

    def search(self, query: str) -> List[Dict]:
        return [m for m in self.messages if query.lower() in m["content"].lower()]

    def to_context(self, max_messages: int = 10) -> str:
        """将最近N条消息转为上下文字符串"""
        recent = self.messages[-max_messages:]
        return "\n".join([f"{m['role']}: {m['content']}" for m in recent])


if __name__ == "__main__":
    print("=" * 50)
    print("📋 Day 3: JSON与数据处理演示")
    print("=" * 50)

    # 基础操作
    print("\n--- JSON基础 ---")
    json_basics()

    # 验证
    print("\n--- JSON验证 ---")
    user_data = {"name": "小明", "age": 25}
    validate_json(user_data, ["name", "age", "email"])  # 缺少email

    # Agent消息
    print("\n--- Agent消息结构 ---")
    msg = AgentMessage(role="user", content="你好！")
    print(f"消息JSON: {msg.to_json()}")

    # 工具调用
    print("\n--- 工具调用 ---")
    call = ToolCall(id="call_001", name="calculate", arguments={"expr": "100+200"})
    print(f"工具调用: {call.to_json()}")

    # Agent记忆
    print("\n--- Agent记忆 ---")
    memory = AgentMemory()
    memory.add_message("user", "我叫小明")
    memory.add_message("assistant", "你好小明！很高兴认识你")
    memory.add_message("user", "我喜欢Python编程")
    memory.save("memory.json")

    results = memory.search("Python")
    print(f"搜索'Python': 找到 {len(results)} 条")

    print(f"\n上下文:\n{memory.to_context(3)}")

    print("\n" + "=" * 50)
    print("✅ Day 3 演示完成！")
    print("=" * 50)


# ============================================
# 📖 代码逐行详解
# ============================================

"""
为了帮助你更深入理解，我们对关键代码块做逐行解释。

【第一部分：JSON基础操作 json_basics()】

    data = {"name": "小明", "age": 25, "scores": [95, 88, 92]}
    ───────────────────────────────────────────────────────
    创建一个Python字典，包含三个key。

    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    ───────────────────────────────────────────────────────
    json.dumps() 把Python对象转成JSON字符串。
    ensure_ascii=False → 中文字符保持原样，不转成\uXXXX
    indent=2 → 格式化输出，每层缩进2个空格

    parsed = json.loads(json_str)
    ───────────────────────────────────────────────────────
    json.loads() 把JSON字符串解析回Python对象。
    注意：这里得到的是一个新字典，和原始data内容相同但对象不同。

【第二部分：JSON验证 validate_json()】

    for field in required_fields:
        if field not in data:
    ───────────────────────────────────────────────────────
    遍历所有必需字段，检查是否存在于data中。
    "field not in data" 在字典上检查的是key，不是value。

    return False
    ───────────────────────────────────────────────────────
    找到第一个缺失字段就返回False，立即终止验证。
    这种"早退"模式避免不必要的检查。

【第三部分：AgentMessage数据类】

    @dataclass
    class AgentMessage:
    ───────────────────────────────────────────────────────
    @dataclass 装饰器自动生成 __init__、__repr__、__eq__ 等方法。
    让我们用更少的代码定义一个数据结构类。

        role: str          # system/user/assistant/tool
        content: str
        timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    ───────────────────────────────────────────────────────
    timestamp 有默认值，所以创建实例时可以不传。
    default_factory 用于可变默认值（如空列表），避免共享引用问题。

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)
    ───────────────────────────────────────────────────────
    asdict() 把dataclass实例转成普通字典。
    组合 json.dumps() 实现完整序列化链。

    @classmethod
    def from_json(cls, json_str: str) -> 'AgentMessage':
        data = json.loads(json_str)
        return cls(**data)
    ───────────────────────────────────────────────────────
    类方法从JSON字符串反序列化。
    cls(**data) 把字典展开成关键字参数，调用 __init__。

【第四部分：ToolCall工具调用结构】

    @dataclass
    class ToolCall:
        id: str
        name: str
        arguments: Dict[str, Any]
    ───────────────────────────────────────────────────────
    三个字段：调用ID（用于匹配结果）、工具名、参数字典。
    arguments 是 Dict[str, Any]，因为参数类型可能是字符串、数字、列表等。

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)
    ───────────────────────────────────────────────────────
    注意这里没有 indent 参数——工具调用的JSON通常是紧凑的一行，
    便于日志记录和传输，减少带宽占用。

【第五部分：AgentMemory记忆系统】

    def save(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)
    ───────────────────────────────────────────────────────
    json.dump() 直接写入文件对象，比 json.dumps() + write() 更高效。
    indent=2 让保存的JSON可读，方便人工检查和调试。

    def search(self, query: str) -> List[Dict]:
        return [m for m in self.messages if query.lower() in m["content"].lower()]
    ───────────────────────────────────────────────────────
    简单的字符串包含搜索。全部转小写实现大小写不敏感。
    返回的是原始消息列表的引用，不是副本。

    def to_context(self, max_messages: int = 10) -> str:
        recent = self.messages[-max_messages:]
        return "\n".join([f"{m['role']}: {m['content']}" for m in recent])
    ───────────────────────────────────────────────────────
        用于把最近N条消息格式化成LLM的上下文字符串。
        注意取负索引 [-max_messages:] 从列表尾部向前取。
"""


# ============================================
# 💡 KEY INSIGHT — 核心洞察
# ============================================

"""
┌─────────────────────────────────────────────────────────────┐
│  💡 KEY INSIGHT #1: JSON是Agent的"通用语言"                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  JSON不只是数据传输格式，它是Agent系统的"神经系统"：            │
│                                                              │
│    用户输入 → 解析JSON → LLM理解 → 生成JSON → 工具执行          │
│       ↑                                           ↓          │
│       └────────────── Agent记忆（JSON）←──────┘              │
│                                                              │
│  理解JSON的序列化/反序列化，就掌握了Agent的数据流。             │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  💡 KEY INSIGHT #2: ensure_ascii=False 是中文处理的标配         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  默认情况下 json.dumps() 会把所有非ASCII字符转成 \uXXXX：       │
│                                                              │
│    json.dumps({"name": "小明"})                               │
│    → '{"name": "\\u5c0f\\u660e"}'   ❌ 难以阅读               │
│                                                              │
│    json.dumps({"name": "小明"}, ensure_ascii=False)           │
│    → '{"name": "小明"}'               ✅ 可读友好              │
│                                                              │
│  调试时用 indent=2，生产环境传输时省略 indent 减少体积。         │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  💡 KEY INSIGHT #3: dataclass + JSON = 黄金组合               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  用 @dataclass 定义数据结构，用 asdict() 序列化：               │
│                                                              │
│    @dataclass                                               │
│    class ToolResult:                                        │
│        call_id: str                                         │
│        result: Any                                          │
│        success: bool = True                                 │
│        error: Optional[str] = None                          │
│                                                              │
│    # 序列化                                                 │
│    json_str = json.dumps(asdict(result))                    │
│                                                              │
│    # 反序列化                                                │
│    result = ToolResult(**json.loads(json_str))               │
│                                                              │
│  好处：类型提示 + 自动方法 + 简洁序列化 = 少bug的代码！          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
"""


# ============================================
# 🐛 常见坑与解决方案
# ============================================

"""
┌─────────────────────────────────────────────────────────────┐
│  🐛 坑1：中文字符变成 \\u5c0f\\u660e                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  错误演示：                                                   │
│    json.dumps({"name": "小明"})                               │
│    → '{"name": "\\u5c0f\\u660e"}'   ❌                       │
│                                                              │
│  原因：json.dumps() 默认 ensure_ascii=True，将非ASCII字符       │
│  转义为 Unicode 转义序列。                                     │
│                                                              │
│  解决：                                                       │
│    json.dumps({"name": "小明"}, ensure_ascii=False)           │
│    → '{"name": "小明"}'                 ✅                    │
│                                                              │
│  何时需要 ensure_ascii=True：网络传输到不懂UTF-8的系统时。        │
│  国内业务99%情况都用 ensure_ascii=False。                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  🐛 坑2：KeyError — 访问不存在的JSON字段                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  错误代码：                                                   │
│    data = {"name": "小明", "age": 25}                         │
│    print(data["email"])  # ❌ KeyError: 'email'               │
│                                                              │
│  原因：JSON中的key不存在时直接访问会报错。                      │
│                                                              │
│  安全写法：                                                   │
│    # 方式1：用 get() 方法，有默认值                           │
│    print(data.get("email", "未知"))   → "未知"               │
│                                                              │
│    # 方式2：先检查是否存在                                   │
│    if "email" in data:                                       │
│        print(data["email"])                                  │
│    else:                                                    │
│        print("没有email字段")                                 │
│                                                              │
│    # 方式3：用 try/except（Pythonic）                          │
│    try:                                                      │
│        print(data["email"])                                  │
│    except KeyError:                                          │
│        print("email字段不存在")                                │
│                                                              │
│  Agent代码中推荐方式1，简洁且安全。                             │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  🐛 坑3：json.decoder.JSONDecodeError — 无效的JSON字符串         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  错误场景：                                                   │
│    invalid_json = '{"name": "小明", age: 25}'  # ❌ age没引号  │
│    parsed = json.loads(invalid_json)                         │
│    # ❌ JSONDecodeError: Expecting property name enclosed   │
│    #    in double quotes (line 1 column 16)                  │
│                                                              │
│    invalid_json = '{"name": "小明",}'  # ❌ 尾部多余逗号       │
│    parsed = json.loads(invalid_json)                         │
│    # ❌ JSONDecodeError: Expecting property name...         │
│                                                              │
│    invalid_json = "{'name': '小明'}"  # ❌ 单引号不是JSON标准   │
│    parsed = json.loads(invalid_json)                         │
│    # ❌ JSONDecodeError: Expecting property name enclosed   │
│    #    in double quotes                                      │
│                                                              │
│  原因：JSON语法严格，单引号、尾部逗号、裸数字都是非法的。          │
│                                                              │
│  安全写法（加异常处理）：                                       │
│    def safe_json_loads(text: str) -> Optional[Dict]:         │
│        try:                                                  │
│            return json.loads(text)                           │
│        except json.JSONDecodeError as e:                     │
│            print(f"JSON解析失败: {e.msg}，位置: {e.pos}")      │
│            return None                                       │
│                                                              │
│  e.msg 告诉你错误原因，e.pos 告诉你出错位置（对调试很有用）。     │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  🐛 坑4：json.loads() vs json.load() 分不清                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  错误：                                                       │
│    with open("data.json", "r") as f:                        │
│        data = json.loads(f)  # ❌ json.loads需要字符串        │
│                                                              │
│  正确：                                                       │
│    with open("data.json", "r") as f:                         │
│        data = json.load(f)  # ✅ json.load读取文件对象         │
│                                                              │
│  记忆口诀：                                                   │
│    • json.loads(s) → s是字符串（string），"s" for string      │
│    • json.load(f)  → f是文件（file），直接读文件对象            │
│                                                              │
│  同理：                                                       │
│    • json.dumps(data) → data转字符串                          │
│    • json.dump(data, f) → data写入文件对象                    │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  🐛 坑5：datetime对象不能直接JSON序列化                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  错误代码：                                                   │
│    from datetime import datetime                             │
│    data = {"created": datetime.now()}                       │
│    json.dumps(data)                                          │
│    # ❌ TypeError: Object of type datetime is not JSON serial│
│                                                              │
│  原因：datetime不是JSON内置类型，无法直接序列化。                │
│                                                              │
│  解决方案：                                                   │
│    # 方案1：转成字符串（最常用）                                │
│    data = {"created": datetime.now().isoformat()}            │
│    # → {"created": "2024-01-15T10:30:00.123456"}              │
│                                                              │
│    # 方案2：自定义JSON编码器                                   │
│    class DateTimeEncoder(json.JSONEncoder):                  │
│        def default(self, obj):                               │
│            if isinstance(obj, datetime):                     │
│                return obj.isoformat()                        │
│            return super().default(obj)                       │
│                                                              │
│    json.dumps(data, cls=DateTimeEncoder)  # ✅               │
│                                                              │
│  我们的代码用 isoformat() 解决了这个问题（见 AgentMessage）。     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
"""


# ============================================
# ✅ 验收标准
# ============================================

"""
完成今日学习后，你应该能够：

  ☑ 能够用 json.dumps() 将Python对象序列化为JSON字符串
  ☑ 能够用 json.loads() 将JSON字符串反序列化为Python对象
  ☑ 能够用 json.dump()/json.load() 读写JSON文件
  ☑ 能够用 ensure_ascii=False 处理中文字符
  ☑ 能够用 dataclass + asdict() 定义并序列化Agent数据结构
  ☑ 能够处理 KeyError 和 JSONDecodeError 等常见异常
  ☑ 能够理解嵌套JSON的访问路径（如 data["user"]["address"]["city"]）
  ☑ 能够实现一个简单的 AgentMemory 记忆系统

  进阶挑战：
  ☑ 能够为自定义类型（如datetime）编写JSON编码器
  ☑ 能够实现带分页的JSON数据结构（pagination）
  ☑ 能够用JSON Schema验证复杂数据结构
"""


# ============================================
# 📚 练习题
# ============================================

"""
📚 练习1：JSON序列化动物园

创建一个Zoo类，包含：
- name: 动物园名称
- animals: 动物列表，每只动物有 name, species, age 三个字段
- location: 地理位置（字典，包含 city 和 country）

实现：
1. to_json() 方法将整个动物园序列化为JSON字符串
2. from_json() 类方法从JSON字符串加载动物园
3. 添加动物后保存到文件，再从文件加载验证

预期输出：
{
  "name": "北京动物园",
  "location": {"city": "北京", "country": "中国"},
  "animals": [
    {"name": "盼盼", "species": "大熊猫", "age": 5},
    {"name": "威威", "species": "东北虎", "age": 3}
  ]
}


📚 练习2：JSON验证器

编写一个 validate_user_data() 函数，验证用户数据：
- 必须有字段：name, email, age
- name 必须是字符串，长度2-20
- email 必须是字符串，包含@
- age 必须是数字，范围18-100

返回 (is_valid: bool, errors: List[str])


📚 练习3：实现一个购物车Cart

CartItem: item_id, name, price, quantity
Cart: items (List[CartItem]), owner, created_at

实现：
1. add_item(item) - 添加商品
2. remove_item(item_id) - 按ID移除
3. get_total() - 计算总价
4. to_json() / from_json() - 序列化
5. merge(other_cart) - 合并另一个购物车（相同item_id的数量累加）


📚 练习4（挑战）：实现一个分页的JSON API响应

实现 PaginatedResponse 类：
- items: 当前页的数据列表
- page: 当前页码（从1开始）
- page_size: 每页条数
- total: 总条数

实现：
- total_pages 属性：总页数
- has_next 属性：是否有下一页
- has_prev 属性：是否有上一页
- to_json() 序列化

示例：
{
  "items": [...],
  "page": 2,
  "page_size": 10,
  "total": 95,
  "total_pages": 10,
  "has_next": true,
  "has_prev": true
}
"""


# ============================================
# 📝 今日小结
# ============================================

"""
┌─────────────────────────────────────────────────────────────┐
│  📝 Day 3 小结                                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  【核心概念】                                                 │
│                                                              │
│    json.loads(s)  →  字符串 → Python对象（反序列化）            │
│    json.dumps(obj) →  Python对象 → 字符串（序列化）            │
│    json.load(f)   →  文件 → Python对象                        │
│    json.dump(o,f) →  Python对象 → 文件                        │
│                                                              │
│  【关键参数】                                                 │
│                                                              │
│    ensure_ascii=False  →  保留中文，不转义                     │
│    indent=2             →  格式化输出，易读                    │
│    default_factory      →  dataclass可变默认值                │
│                                                              │
│  【Agent数据结构设计模式】                                     │
│                                                              │
│    @dataclass           →  简洁定义 + 自动方法                  │
│    asdict(instance)    →  dataclass → dict                   │
│    cls(**dict)          →  dict → dataclass                   │
│                                                              │
│  【常见错误】                                                 │
│                                                              │
│    KeyError             →  用 .get() 或 try/except             │
│    JSONDecodeError      →  加 try/except 捕获                  │
│    \uXXXX 中文乱码       →  ensure_ascii=False                  │
│    datetime不可序列化    →  转isoformat()字符串                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
"""
