#!/usr/bin/env python3
"""
Day 17: 项目整合 — 工具+记忆+浏览器组合
演示模块集成、安全机制、日志和集成测试
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps

# ============================================================
# 第一部分：错误处理和 AppError
# ============================================================

class AppError(Exception):
    """应用级异常"""
    def __init__(self, code: str, message: str, details: dict = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(f"[{code}] {message}")


class ErrorHandler:
    """统一错误处理"""
    
    @staticmethod
    def handle(e: Exception) -> dict:
        if isinstance(e, AppError):
            return {
                "error": e.code,
                "message": e.message,
                "details": e.details
            }
        elif isinstance(e, ValueError):
            return {
                "error": "INVALID_INPUT",
                "message": str(e)
            }
        else:
            logging.error(f"Unexpected error: {e}", exc_info=True)
            return {
                "error": "INTERNAL_ERROR",
                "message": "服务器内部错误"
            }


# ============================================================
# 第二部分：安全机制
# ============================================================

class InputFilter:
    """输入过滤器"""
    
    MAX_LENGTH = 2000
    BLOCKED_PATTERNS = [
        r'<script>',
        r'javascript:',
        r'onerror=',
        r'SQL注入',
    ]
    
    @classmethod
    def filter(cls, text: str) -> str:
        # 1. 长度检查
        if len(text) > cls.MAX_LENGTH:
            raise AppError("INPUT_TOO_LONG", f"输入超过{cls.MAX_LENGTH}字符")
        
        if not text or not text.strip():
            raise AppError("EMPTY_INPUT", "输入不能为空")
        
        # 2. 敏感词过滤
        for pattern in cls.BLOCKED_PATTERNS:
            if pattern.lower() in text.lower():
                raise AppError("SENSITIVE_CONTENT", "输入包含不允许的内容")
        
        # 3. 格式规范化
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)
        
        return text


class OutputAuditor:
    """输出审核器"""
    
    SENSITIVE_KEYWORDS = ["密码", "密钥", "token", "api_key", "secret"]
    
    @classmethod
    def audit(cls, text: str) -> str:
        if not text:
            return "抱歉，我没有获得有效的回复。"
        
        # 检测敏感信息泄露
        for keyword in cls.SENSITIVE_KEYWORDS:
            if keyword.lower() in text.lower():
                text = text.replace(keyword, "*" * len(keyword))
        
        return text


class RateLimiter:
    """速率限制器"""
    
    def __init__(self, max_calls: int = 10, window_seconds: int = 60):
        self.max_calls = max_calls
        self.window = window_seconds
        self.calls: Dict[str, List[float]] = {}
    
    def is_allowed(self, key: str) -> bool:
        now = time.time()
        
        # 清理过期记录
        if key in self.calls:
            self.calls[key] = [t for t in self.calls[key] if now - t < self.window]
        
        # 检查限制
        if key in self.calls and len(self.calls[key]) >= self.max_calls:
            return False
        
        # 记录调用
        self.calls.setdefault(key, []).append(now)
        return True
    
    def get_remaining(self, key: str) -> int:
        now = time.time()
        if key not in self.calls:
            return self.max_calls
        
        active = [t for t in self.calls[key] if now - t < self.window]
        return max(0, self.max_calls - len(active))


import re


# ============================================================
# 第三部分：日志系统
# ============================================================

class LogManager:
    """日志管理器"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # 配置根日志
        self.logger = logging.getLogger("agent_system")
        self.logger.setLevel(logging.INFO)
        
        # 文件处理器
        file_handler = logging.FileHandler(
            self.log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        )
        file_handler.setLevel(logging.INFO)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        
        # 格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message: str, **kwargs):
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, exc_info: bool = False, **kwargs):
        self.logger.error(message, exc_info=exc_info, extra=kwargs)


# 全局日志实例
log_manager = LogManager()


# ============================================================
# 第四部分：监控指标
# ============================================================

class MetricsCollector:
    """简单的指标收集器（Prometheus风格）"""
    
    def __init__(self):
        self.counters: Dict[str, int] = {}
        self.histograms: Dict[str, List[float]] = {}
        self.gauges: Dict[str, float] = {}
    
    def inc(self, name: str, value: int = 1):
        """递增计数器"""
        self.counters[name] = self.counters.get(name, 0) + value
    
    def observe(self, name: str, value: float):
        """观察直方图值"""
        if name not in self.histograms:
            self.histograms[name] = []
        self.histograms[name].append(value)
    
    def set(self, name: str, value: float):
        """设置仪表值"""
        self.gauges[name] = value
    
    def get_counter(self, name: str) -> int:
        return self.counters.get(name, 0)
    
    def get_histogram_percentile(self, name: str, percentile: float) -> float:
        values = sorted(self.histograms.get(name, []))
        if not values:
            return 0.0
        idx = int(len(values) * percentile / 100)
        return values[min(idx, len(values) - 1)]
    
    def get_summary(self) -> dict:
        return {
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms_p99": {
                name: self.get_histogram_percentile(name, 99)
                for name in self.histograms
            }
        }


# 全局指标收集器
metrics = MetricsCollector()


# ============================================================
# 第五部分：数据模型
# ============================================================

@dataclass
class Message:
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Document:
    content: str
    metadata: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(hash(time.time())))


@dataclass
class ChatRequest:
    message: str
    session_id: Optional[str] = None


@dataclass
class ChatResponse:
    answer: str
    sources: List[dict] = field(default_factory=list)
    sentiment: str = "neutral"
    session_id: Optional[str] = None


# ============================================================
# 第六部分：核心服务
# ============================================================

class KnowledgeBase:
    """知识库"""
    
    def __init__(self):
        self.documents: List[Document] = []
        self._init_sample_data()
    
    def _init_sample_data(self):
        sample_docs = [
            ("我们的退货政策是收到商品后7天内可申请退换货。", 
             {"category": "售后", "source": "policy"}),
            ("客服工作时间：工作日9:00-18:00。",
             {"category": "服务时间", "source": "policy"}),
            ("密码重置：请访问设置页面，点击忘记密码。",
             {"category": "账户", "source": "faq"}),
        ]
        for content, metadata in sample_docs:
            self.add_document(content, metadata)
    
    def add_document(self, content: str, metadata: dict = None) -> Document:
        doc = Document(content, metadata)
        self.documents.append(doc)
        log_manager.info(f"添加文档", doc_id=doc.id, content_length=len(content))
        return doc
    
    def search(self, query: str, top_k: int = 5) -> List[Document]:
        query_words = set(query.lower().split())
        results = []
        
        for doc in self.documents:
            doc_words = set(doc.content.lower().split())
            common = query_words & doc_words
            if common:
                score = len(common) / max(len(query_words), 1)
                results.append((doc, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        metrics.inc("kb_search_total")
        return [doc for doc, score in results[:top_k]]
    
    def count(self) -> int:
        return len(self.documents)


class DialogueManager:
    """对话管理器"""
    
    def __init__(self, max_history: int = 10):
        self.messages: List[Message] = []
        self.max_history = max_history
    
    def add_message(self, role: str, content: str) -> Message:
        msg = Message(role=role, content=content)
        self.messages.append(msg)
        
        if len(self.messages) > self.max_history * 2:
            self.messages = self.messages[-self.max_history * 2:]
        
        return msg
    
    def get_history(self) -> List[dict]:
        return [{"role": m.role, "content": m.content, "timestamp": m.timestamp.isoformat()} 
                for m in self.messages]
    
    def get_context(self) -> str:
        context = []
        for msg in self.messages[-6:]:
            role = "用户" if msg.role == "user" else "助手"
            context.append(f"{role}: {msg.content}")
        return "\n".join(context)
    
    def clear(self):
        self.messages.clear()


class SentimentAnalyzer:
    """情感分析器（简化版）"""
    
    POSITIVE_WORDS = {"好", "棒", "谢谢", "满意", "喜欢", "太好了"}
    NEGATIVE_WORDS = {"差", "烂", "垃圾", "失望", "不满", "投诉", "太差"}
    
    def analyze(self, text: str) -> str:
        text_lower = text.lower()
        pos = sum(1 for w in self.POSITIVE_WORDS if w in text_lower)
        neg = sum(1 for w in self.NEGATIVE_WORDS if w in text_lower)
        
        if neg > pos:
            return "negative"
        elif pos > neg:
            return "positive"
        return "neutral"


# ============================================================
# 第七部分：Agent 系统（集成）
# ============================================================

class AgentSystem:
    """Agent 系统（集成各模块）"""
    
    def __init__(self):
        self.kb = KnowledgeBase()
        self.dialogue_managers: Dict[str, DialogueManager] = {}
        self.sentiment = SentimentAnalyzer()
        self.rate_limiter = RateLimiter(max_calls=10, window_seconds=60)
        self.input_filter = InputFilter()
        self.output_auditor = OutputAuditor()
        
        log_manager.info("AgentSystem 初始化完成")
    
    def get_dialogue_manager(self, session_id: str) -> DialogueManager:
        if session_id not in self.dialogue_managers:
            self.dialogue_managers[session_id] = DialogueManager()
        return self.dialogue_managers[session_id]
    
    def chat(self, request: ChatRequest) -> ChatResponse:
        """处理聊天请求"""
        start_time = time.time()
        session_id = request.session_id or "default"
        
        try:
            # 1. 速率限制检查
            if not self.rate_limiter.is_allowed(session_id):
                metrics.inc("rate_limit_exceeded")
                raise AppError("RATE_LIMIT", "请求过于频繁，请稍后再试")
            
            # 2. 输入过滤
            filtered_input = self.input_filter.filter(request.message)
            log_manager.info(f"处理消息", session_id=session_id, 
                           input_length=len(filtered_input))
            
            # 3. 情感分析
            sentiment = self.sentiment.analyze(filtered_input)
            metrics.inc("sentiment_analysis", 1)
            
            # 4. RAG 检索
            docs = self.kb.search(filtered_input, top_k=3)
            
            # 5. 获取对话管理器
            dm = self.get_dialogue_manager(session_id)
            
            # 6. 生成回复（简化）
            answer = self._generate_answer(filtered_input, docs, dm)
            
            # 7. 输出审核
            audited_answer = self.output_auditor.audit(answer)
            
            # 8. 保存对话历史
            dm.add_message("user", filtered_input)
            dm.add_message("assistant", audited_answer)
            
            # 9. 记录指标
            latency = time.time() - start_time
            metrics.observe("chat_latency", latency)
            metrics.inc("chat_success")
            
            log_manager.info(f"回复生成成功", session_id=session_id, 
                           latency_ms=int(latency * 1000))
            
            return ChatResponse(
                answer=audited_answer,
                sources=[{"content": doc.content, "metadata": doc.metadata} 
                        for doc in docs],
                sentiment=sentiment,
                session_id=session_id
            )
            
        except AppError as e:
            metrics.inc("chat_error", 1)
            log_manager.error(f"应用错误", code=e.code, message=e.message)
            raise
        except Exception as e:
            metrics.inc("chat_error", 1)
            log_manager.error(f"未知错误", error=str(e), exc_info=True)
            raise AppError("INTERNAL_ERROR", "处理请求时发生错误")
    
    def _generate_answer(self, question: str, docs: List[Document], 
                         dm: DialogueManager) -> str:
        """生成回复"""
        if not docs:
            return "抱歉，我没有找到相关信息。建议您联系人工客服获取帮助。"
        
        best_doc = docs[0]
        context = dm.get_context()
        
        # 简化：直接返回知识库内容
        answer = f"根据相关信息：{best_doc.content}"
        
        if context:
            answer += f"\n\n[上下文参考] {context[-100:]}"
        
        return answer
    
    def reset_session(self, session_id: str) -> dict:
        if session_id in self.dialogue_managers:
            self.dialogue_managers[session_id].clear()
            log_manager.info(f"会话重置", session_id=session_id)
        
        return {"message": f"会话 {session_id} 已重置"}
    
    def get_stats(self) -> dict:
        """获取系统统计"""
        return {
            "sessions": len(self.dialogue_managers),
            "kb_documents": self.kb.count(),
            "metrics": metrics.get_summary()
        }


# ============================================================
# 第八部分：API 层（Flask 示例）
# ============================================================

from flask import Flask, request, jsonify

app = Flask(__name__)
agent_system = AgentSystem()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        chat_request = ChatRequest(
            message=data.get("message", ""),
            session_id=data.get("session_id")
        )
        
        response = agent_system.chat(chat_request)
        
        return jsonify({
            "answer": response.answer,
            "sources": response.sources,
            "sentiment": response.sentiment,
            "session_id": response.session_id
        })
    
    except AppError as e:
        return jsonify(ErrorHandler.handle(e)), 400
    except Exception as e:
        return jsonify(ErrorHandler.handle(e)), 500


@app.route("/reset", methods=["POST"])
def reset():
    session_id = request.args.get("session_id", "default")
    result = agent_system.reset_session(session_id)
    return jsonify(result)


@app.route("/stats", methods=["GET"])
def stats():
    return jsonify(agent_system.get_stats())


# ============================================================
# 第九部分：集成测试
# ============================================================

import pytest


class TestInputFilter:
    """输入过滤器测试"""
    
    def test_normal_input(self):
        result = InputFilter.filter("Hello, how are you?")
        assert result == "Hello, how are you?"
    
    def test_empty_input(self):
        with pytest.raises(AppError) as exc_info:
            InputFilter.filter("")
        assert exc_info.value.code == "EMPTY_INPUT"
    
    def test_too_long_input(self):
        long_text = "a" * 3000
        with pytest.raises(AppError) as exc_info:
            InputFilter.filter(long_text)
        assert exc_info.value.code == "INPUT_TOO_LONG"
    
    def test_script_tag_blocked(self):
        with pytest.raises(AppError) as exc_info:
            InputFilter.filter("<script>alert('xss')</script>")
        assert exc_info.value.code == "SENSITIVE_CONTENT"


class TestRateLimiter:
    """速率限制器测试"""
    
    def test_allows_within_limit(self):
        limiter = RateLimiter(max_calls=3, window_seconds=60)
        assert limiter.is_allowed("user1") is True
        assert limiter.is_allowed("user1") is True
        assert limiter.is_allowed("user1") is True
    
    def test_blocks_over_limit(self):
        limiter = RateLimiter(max_calls=2, window_seconds=60)
        assert limiter.is_allowed("user2") is True
        assert limiter.is_allowed("user2") is True
        assert limiter.is_allowed("user2") is False


class TestAgentSystem:
    """Agent 系统集成测试"""
    
    @pytest.fixture
    def agent(self):
        return AgentSystem()
    
    def test_chat_success(self, agent):
        request = ChatRequest(message="退货政策是什么？", session_id="test")
        response = agent.chat(request)
        
        assert response.answer is not None
        assert len(response.answer) > 0
        assert response.sources is not None
    
    def test_chat_with_sentiment(self, agent):
        request = ChatRequest(message="这个产品太棒了！", session_id="test")
        response = agent.chat(request)
        
        assert response.sentiment in ["positive", "neutral"]
    
    def test_rate_limit(self, agent):
        # 快速发送多个请求
        for i in range(11):
            try:
                request = ChatRequest(message=f"测试{i}", session_id="rate_test")
                agent.chat(request)
            except AppError as e:
                if e.code == "RATE_LIMIT":
                    assert True
                    return
        
        pytest.fail("Should have been rate limited")


class TestAPI:
    """API 层测试"""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"
    
    def test_chat_endpoint(self, client):
        response = client.post("/chat", json={
            "message": "你好",
            "session_id": "test"
        })
        assert response.status_code == 200
        data = response.get_json()
        assert "answer" in data
    
    def test_chat_invalid_input(self, client):
        response = client.post("/chat", json={
            "message": "<script>alert('xss')</script>",
            "session_id": "test"
        })
        assert response.status_code == 400


# ============================================================
# 第十部分：主程序
# ============================================================

def run_demo():
    """运行演示"""
    print("=" * 60)
    print("🔗 Day 17: 项目整合演示")
    print("=" * 60)
    
    # 创建 Agent 系统
    agent = AgentSystem()
    
    # 测试对话
    print("\n💬 测试对话流程：")
    
    questions = [
        "我想退货可以吗？",
        "你们的退货政策是什么？",
        "客服什么时候上班？"
    ]
    
    for q in questions:
        print(f"\n用户: {q}")
        try:
            request = ChatRequest(message=q, session_id="demo")
            response = agent.chat(request)
            print(f"助手: {response.answer}")
            print(f"情感: {response.sentiment} | 来源: {len(response.sources)} 个")
        except AppError as e:
            print(f"错误: [{e.code}] {e.message}")
    
    # 打印统计
    print("\n📊 系统统计：")
    stats = agent.get_stats()
    print(f"   活跃会话: {stats['sessions']}")
    print(f"   知识库文档: {stats['kb_documents']}")
    print(f"   指标: {stats['metrics']['counters']}")


def run_api():
    """运行 API 服务器"""
    print("=" * 60)
    print("🚀 启动 API 服务器...")
    print("=" * 60)
    print("API 端点：")
    print("  GET  /health - 健康检查")
    print("  POST /chat   - 发送消息")
    print("  POST /reset  - 重置会话")
    print("  GET  /stats  - 系统统计")
    print()
    app.run(host="0.0.0.0", port=8000, debug=False)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Day 17 项目整合演示")
    parser.add_argument("--api", action="store_true", help="启动 API 服务器")
    parser.add_argument("--test", action="store_true", help="运行测试")
    
    args = parser.parse_args()
    
    if args.test:
        pytest.main([__file__, "-v", "--tb=short"])
    elif args.api:
        run_api()
    else:
        run_demo()
