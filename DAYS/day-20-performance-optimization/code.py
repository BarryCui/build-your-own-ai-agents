#!/usr/bin/env python3
"""
Day 20: 性能优化 — Token优化、缓存、并发处理、监控
"""

import os
import sys
import time
import json
import hashlib
import asyncio
import functools
from typing import Any, Optional, Dict, List, Callable
from dataclasses import dataclass, field
from collections import OrderedDict
from datetime import datetime, timedelta
from contextlib import contextmanager

# ============================================================
# 第一部分：性能分析工具
# ============================================================

class Timer:
    """简单的计时器"""
    
    def __init__(self, name: str = ""):
        self.name = name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.perf_counter()
        elapsed = (self.end_time - self.start_time) * 1000
        print(f"[Timer:{self.name}] {elapsed:.2f}ms")
    
    @property
    def elapsed_ms(self) -> float:
        if self.end_time and self.start_time:
            return (self.end_time - self.start_time) * 1000
        return 0


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.metrics: Dict[str, List[float]] = {}
        self.counters: Dict[str, int] = {}
    
    def record(self, name: str, duration_ms: float):
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(duration_ms)
    
    def count(self, name: str, value: int = 1):
        self.counters[name] = self.counters.get(name, 0) + value
    
    def get_stats(self, name: str) -> Dict:
        if name not in self.metrics or not self.metrics[name]:
            return {}
        
        values = sorted(self.metrics[name])
        n = len(values)
        
        return {
            "count": n,
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / n,
            "p50": values[n // 2],
            "p95": values[int(n * 0.95)],
            "p99": values[int(n * 0.99)] if n >= 100 else values[-1],
        }
    
    def get_all_stats(self) -> Dict:
        return {name: self.get_stats(name) for name in self.metrics}
    
    def reset(self):
        self.metrics.clear()
        self.counters.clear()


# 全局监控器
monitor = PerformanceMonitor()


# ============================================================
# 第二部分：Token 优化
# ============================================================

class TokenEstimator:
    """Token 估算器（简化版）"""
    
    @staticmethod
    def estimate(text: str) -> int:
        """估算 Token 数量"""
        if not text:
            return 0
        # 粗略估算：中文按字符，英文按单词
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        english_words = len(text.split())
        other_chars = len(text) - chinese_chars
        
        return int(chinese_chars * 1.5 + english_words * 0.25 + other_chars * 0.5)


class DialogueHistory:
    """带 Token 控制的历史对话"""
    
    MAX_TOKENS = 4096
    RESERVE_TOKENS = 512  # 保留给回复
    SYSTEM_PROMPT_TOKENS = 200  # 系统提示预估
    
    def __init__(self, max_tokens: int = MAX_TOKENS):
        self.max_tokens = max_tokens
        self.messages = []
    
    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        self._ensure_token_limit()
    
    def _estimate_tokens(self) -> int:
        total = TokenEstimator.estimate(
            f"system: {self.messages[0]['content']}" if self.messages else ""
        )
        for msg in self.messages:
            total += TokenEstimator.estimate(f"{msg['role']}: {msg['content']}")
        return total
    
    def _ensure_token_limit(self):
        """确保不超出 Token 限制"""
        while self._estimate_tokens() > self.max_tokens - self.RESERVE_TOKENS:
            if len(self.messages) <= 2:  # 至少保留系统消息和一条对话
                break
            self.messages.pop(1)  # 移除最旧的用户消息
    
    def get_context(self) -> List[Dict]:
        """获取上下文"""
        return self.messages
    
    def clear(self):
        self.messages.clear()


class PromptCompressor:
    """Prompt 压缩器"""
    
    @staticmethod
    def compress_long_text(text: str, max_length: int = 500) -> str:
        """压缩长文本"""
        if len(text) <= max_length:
            return text
        
        # 保留开头和结尾
        keep_start = max_length // 2
        keep_end = max_length - keep_start
        return text[:keep_start] + f"\n...（省略{(len(text) - max_length)}字符）...\n" + text[-keep_end:]
    
    @staticmethod
    def compress_system_prompt(prompt: str) -> str:
        """精简系统提示"""
        # 移除冗余描述
        lines = prompt.split("\n")
        important_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # 保留指令性语句
            if any(kw in line for kw in ["你", "必须", "应该", "禁止", "记住"]):
                important_lines.append(line)
        
        if not important_lines:
            return prompt[:200] + "..." if len(prompt) > 200 else prompt
        
        return "\n".join(important_lines[:5])


# ============================================================
# 第三部分：缓存实现
# ============================================================

class LRUCache:
    """LRU 缓存"""
    
    def __init__(self, capacity: int = 128):
        self.capacity = capacity
        self.cache: OrderedDict = OrderedDict()
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            self.hits += 1
            self.cache.move_to_end(key)
            return self.cache[key]
        self.misses += 1
        return None
    
    def put(self, key: str, value: Any):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)
    
    def clear(self):
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0
    
    def __len__(self) -> int:
        return len(self.cache)


class ResponseCache:
    """LLM 响应缓存"""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 3600):
        self.cache = LRUCache(capacity=max_size)
        self.ttl_seconds = ttl_seconds
        self.timestamps: Dict[str, datetime] = {}
    
    def _hash(self, prompt: str) -> str:
        return hashlib.sha256(prompt.encode()).hexdigest()
    
    def get(self, prompt: str) -> Optional[str]:
        key = self._hash(prompt)
        value = self.cache.get(key)
        
        if value:
            # 检查是否过期
            if key in self.timestamps:
                age = datetime.now() - self.timestamps[key]
                if age.total_seconds() > self.ttl_seconds:
                    # 过期，删除
                    del self.cache.cache[key]
                    del self.timestamps[key]
                    return None
            return value
        
        return None
    
    def set(self, prompt: str, response: str):
        key = self._hash(prompt)
        self.cache.put(key, response)
        self.timestamps[key] = datetime.now()
    
    def clear_expired(self):
        """清理过期缓存"""
        now = datetime.now()
        expired_keys = [
            k for k, t in self.timestamps.items()
            if (now - t).total_seconds() > self.ttl_seconds
        ]
        for k in expired_keys:
            if k in self.cache.cache:
                del self.cache.cache[k]
            del self.timestamps[k]


# ============================================================
# 第四部分：异步并发处理
# ============================================================

async def async_call_with_retry(
    coro_func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    *args, **kwargs
) -> Any:
    """带重试的异步调用"""
    for attempt in range(max_retries):
        try:
            return await coro_func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            delay = base_delay * (2 ** attempt)
            print(f"Attempt {attempt + 1} failed: {e}, retrying in {delay}s...")
            await asyncio.sleep(delay)


async def bounded_concurrent_calls(
    coros: List[Callable],
    max_concurrent: int = 5
) -> List[Any]:
    """限制并发数的批量调用"""
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def bounded_coro(coro_func):
        async with semaphore:
            return await coro_func()
    
    tasks = [bounded_coro(coro) for coro in coros]
    return await asyncio.gather(*tasks)


class AsyncRateLimiter:
    """异步速率限制器"""
    
    def __init__(self, max_calls: int, window_seconds: float):
        self.max_calls = max_calls
        self.window = window_seconds
        self.calls: List[float] = []
    
    async def acquire(self):
        """获取许可"""
        now = time.time()
        
        # 清理过期的调用记录
        self.calls = [t for t in self.calls if now - t < self.window]
        
        if len(self.calls) >= self.max_calls:
            # 需要等待
            wait_time = self.calls[0] + self.window - now
            if wait_time > 0:
                await asyncio.sleep(wait_time)
                self.calls = [t for t in self.calls if time.time() - t < self.window]
        
        self.calls.append(time.time())
    
    async def __aenter__(self):
        await self.acquire()
        return self
    
    async def __aexit__(self, *args):
        pass


# ============================================================
# 第五部分：监控指标
# ============================================================

class MetricsCollector:
    """指标收集器"""
    
    def __init__(self):
        self.counters: Dict[str, int] = {}
        self.histograms: Dict[str, List[float]] = {}
        self.gauges: Dict[str, float] = {}
        self.start_time = time.time()
    
    def inc(self, name: str, value: int = 1):
        """递增计数器"""
        self.counters[name] = self.counters.get(name, 0) + value
    
    def record(self, name: str, value: float):
        """记录直方图值"""
        if name not in self.histograms:
            self.histograms[name] = []
        self.histograms[name].append(value)
    
    def set(self, name: str, value: float):
        """设置仪表值"""
        self.gauges[name] = value
    
    def get_percentile(self, name: str, percentile: float) -> float:
        values = sorted(self.histograms.get(name, []))
        if not values:
            return 0.0
        idx = int(len(values) * percentile / 100)
        return values[min(idx, len(values) - 1)]
    
    def get_summary(self) -> Dict:
        uptime = time.time() - self.start_time
        
        summary = {
            "uptime_seconds": uptime,
            "uptime_human": str(timedelta(seconds=int(uptime))),
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": {}
        }
        
        for name in self.histograms:
            values = self.histograms[name]
            if values:
                summary["histograms"][name] = {
                    "count": len(values),
                    "min": min(values),
                    "max": max(values),
                    "avg": sum(values) / len(values),
                    "p50": self.get_percentile(name, 50),
                    "p95": self.get_percentile(name, 95),
                    "p99": self.get_percentile(name, 99),
                }
        
        return summary
    
    def reset(self):
        self.counters.clear()
        self.histograms.clear()
        self.gauges.clear()


# 全局指标收集器
metrics = MetricsCollector()


# ============================================================
# 第六部分：示例应用
# ============================================================

class OptimizedRAG:
    """优化后的 RAG 系统"""
    
    def __init__(self):
        self.dialogue = DialogueHistory()
        self.response_cache = ResponseCache(max_size=500, ttl_seconds=1800)
        self.token_stats = {"total_input": 0, "total_output": 0, "cache_hits": 0}
        monitor.count("rag_init")
    
    def query(self, question: str, use_cache: bool = True) -> Dict:
        """查询（带优化）"""
        with Timer("rag_query") as timer:
            # 1. 检查缓存
            if use_cache:
                cached = self.response_cache.get(question)
                if cached:
                    self.token_stats["cache_hits"] += 1
                    monitor.count("cache_hit")
                    return {"answer": cached, "cached": True, "latency_ms": timer.elapsed_ms}
            
            monitor.count("cache_miss")
            
            # 2. 估算输入 Token
            input_tokens = TokenEstimator.estimate(question)
            context_tokens = TokenEstimator.estimate(
                "\n".join(m["content"] for m in self.dialogue.get_context())
            )
            total_input = input_tokens + context_tokens
            
            # 3. 模拟 LLM 调用
            time.sleep(0.1)  # 模拟 API 延迟
            
            # 4. 模拟回复
            answer = f"根据您的问题「{question[:20]}...」，这是优化后的回答。"
            
            # 5. 估算输出 Token
            output_tokens = TokenEstimator.estimate(answer)
            self.token_stats["total_input"] += total_input
            self.token_stats["total_output"] += output_tokens
            
            # 6. 保存对话
            self.dialogue.add_message("user", question)
            self.dialogue.add_message("assistant", answer)
            
            # 7. 缓存响应
            if use_cache:
                self.response_cache.set(question, answer)
            
            # 8. 记录指标
            monitor.record("rag_latency", timer.elapsed_ms)
            monitor.count("rag_requests")
            metrics.record("token_input", total_input)
            metrics.record("token_output", output_tokens)
            
            return {
                "answer": answer,
                "cached": False,
                "input_tokens": total_input,
                "output_tokens": output_tokens,
                "latency_ms": timer.elapsed_ms
            }
    
    def get_stats(self) -> Dict:
        return {
            "token_stats": self.token_stats,
            "cache_hit_rate": self.response_cache.cache.get_hit_rate(),
            "performance": monitor.get_all_stats(),
            "metrics": metrics.get_summary()
        }


# ============================================================
# 第七部分：演示和测试
# ============================================================

async def run_async_demo():
    """异步并发演示"""
    print("\n" + "=" * 60)
    print("⚡ 异步并发处理演示")
    print("=" * 60)
    
    async def mock_api_call(id: int) -> str:
        await asyncio.sleep(0.5)  # 模拟 API 延迟
        return f"Result {id}"
    
    # 准备10个任务
    tasks = [mock_api_call(i) for i in range(10)]
    
    # 顺序执行
    print("\n📝 顺序执行（预期 5 秒）...")
    start = time.time()
    sequential_results = []
    for t in tasks:
        sequential_results.append(await t)
    sequential_time = time.time() - start
    print(f"   实际用时: {sequential_time:.2f} 秒")
    
    # 并发执行（限制5个）
    print("\n⚡ 并发执行（限制5个，预期 1 秒）...")
    start = time.time()
    concurrent_results = await bounded_concurrent_calls(tasks, max_concurrent=5)
    concurrent_time = time.time() - start
    print(f"   实际用时: {concurrent_time:.2f} 秒")
    
    print(f"\n🚀 加速比: {sequential_time/concurrent_time:.1f}x")


def run_optimization_demo():
    """性能优化演示"""
    print("\n" + "=" * 60)
    print("🎯 RAG 性能优化演示")
    print("=" * 60)
    
    rag = OptimizedRAG()
    
    # 第一次查询（无缓存）
    print("\n📝 第一次查询:")
    result1 = rag.query("什么是人工智能？", use_cache=False)
    print(f"   回答: {result1['answer'][:50]}...")
    print(f"   延迟: {result1['latency_ms']:.2f}ms")
    
    # 第二次查询（有缓存）
    print("\n📝 第二次查询（相同问题）:")
    result2 = rag.query("什么是人工智能？", use_cache=True)
    print(f"   回答: {result2['answer'][:50]}...")
    print(f"   延迟: {result2['latency_ms']:.2f}ms")
    print(f"   来自缓存: {result2['cached']}")
    
    # Token 统计
    print("\n📊 Token 统计:")
    stats = rag.get_stats()
    print(f"   总输入 Token: {stats['token_stats']['total_input']}")
    print(f"   总输出 Token: {stats['token_stats']['total_output']}")
    print(f"   缓存命中率: {stats['cache_hit_rate']*100:.1f}%")
    
    # 性能统计
    print("\n📈 性能统计:")
    perf = stats["performance"]
    if "rag_latency" in perf:
        p = perf["rag_latency"]
        print(f"   RAG 延迟 - P50: {p['p50']:.2f}ms, P95: {p['p95']:.2f}ms, P99: {p['p99']:.2f}ms")


def main():
    print("=" * 60)
    print("🚀 Day 20: 性能优化演示")
    print("=" * 60)
    
    # Token 优化演示
    print("\n" + "=" * 60)
    print("💰 Token 优化演示")
    print("=" * 60)
    
    dialogue = DialogueHistory()
    
    # 添加对话
    dialogue.add_message("system", "你是一个有帮助的助手。")
    dialogue.add_message("user", "你好，我叫张三。")
    dialogue.add_message("assistant", "你好张三，有什么可以帮助你的吗？")
    
    # 添加长对话
    for i in range(20):
        dialogue.add_message("user", f"这是第{i}条消息，内容较长" * 10)
        dialogue.add_message("assistant", f"回复{i}" * 20)
    
    print(f"\n当前消息数: {len(dialogue.messages)}")
    print(f"预估 Token: {dialogue._estimate_tokens()}")
    print("\n超出限制后自动截断...")
    print(f"截断后消息数: {len(dialogue.messages)}")
    print(f"预估 Token: {dialogue._estimate_tokens()}")
    
    # Prompt 压缩演示
    print("\n" + "-" * 40)
    print("📝 Prompt 压缩演示:")
    long_prompt = """
你是一个专业的客服助手。你应该：
1. 礼貌地回答用户的问题
2. 提供准确的信息
3. 如果不确定，要诚实告知用户
4. 不要编造任何信息
5. 保持专业和耐心
6. 记住用户的历史对话
请始终遵守以上规则。
""".strip()
    
    compressed = PromptCompressor.compress_system_prompt(long_prompt)
    print(f"\n原始长度: {len(long_prompt)} 字符")
    print(f"压缩后: {len(compressed)} 字符")
    print(f"压缩率: {(1 - len(compressed)/len(long_prompt))*100:.1f}%")
    
    # RAG 性能优化演示
    run_optimization_demo()
    
    # 异步并发演示
    asyncio.run(run_async_demo())
    
    print("\n" + "=" * 60)
    print("✅ 演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
