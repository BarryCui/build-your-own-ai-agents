"""
Day 3: JSON与数据处理
=====================

运行: python code.py
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict, field


def json_basics():
    data = {"name": "小明", "age": 25, "scores": [95, 88, 92]}
    print("Python dict → JSON:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    parsed = json.loads(json.dumps(data))
    print(f"\n解析: {parsed['name']}, {parsed['age']}岁")


def validate_json(data: Dict, required: List[str]) -> bool:
    for f in required:
        if f not in data:
            print(f"❌ 缺少字段: {f}")
            return False
    print("✅ JSON验证通过")
    return True


@dataclass
class AgentMessage:
    role: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, s: str) -> 'AgentMessage':
        return cls(**json.loads(s))


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: Dict[str, Any]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


class AgentMemory:
    def __init__(self):
        self.messages: List[Dict] = []

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content, "timestamp": datetime.now().isoformat()})

    def save(self, path: str):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)

    def search(self, query: str) -> List[Dict]:
        return [m for m in self.messages if query.lower() in m["content"].lower()]

    def context(self, n: int = 5) -> str:
        recent = self.messages[-n:]
        return "\n".join([f"{m['role']}: {m['content']}" for m in recent])


if __name__ == "__main__":
    print("=" * 50)
    print("📋 Day 3: JSON与数据处理")
    print("=" * 50)

    print("\n--- JSON基础 ---")
    json_basics()

    print("\n--- 验证 ---")
    validate_json({"name": "小明"}, ["name", "age"])

    print("\n--- Agent消息 ---")
    msg = AgentMessage(role="user", content="你好！")
    print(msg.to_json())

    print("\n--- 工具调用 ---")
    call = ToolCall(id="call_1", name="search", arguments={"query": "天气"})
    print(call.to_json())

    print("\n--- Agent记忆 ---")
    mem = AgentMemory()
    mem.add("user", "我叫小明")
    mem.add("assistant", "你好小明！")
    mem.save("memory.json")
    results = mem.search("小明")
    print(f"搜索结果: {len(results)}条")
    print(mem.context())

    print("\n✅ Day 3 完成！")
