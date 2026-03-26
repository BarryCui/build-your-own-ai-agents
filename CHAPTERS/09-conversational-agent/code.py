"""
Chapter 9: Conversational Agent
==================================

An AI agent designed for natural, multi-turn conversations.

Unlike single-shot Q&A, conversational agents maintain context
across multiple exchanges. This chapter implements a sliding
window context manager that keeps recent conversation history
while staying within token limits.

What you'll learn:
- Managing conversation history with sliding windows
- Token estimation for context management
- Dialogue act recognition
- Building coherent multi-turn conversations

Usage:
    python code.py

Requirements:
    pip install openai

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key
"""

import os
import time
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI SDK not installed. Install with: pip install openai")

# ============================================
# Configuration
# ============================================

API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")

if OPENAI_AVAILABLE and API_KEY != "YOUR_API_KEY_HERE":
    client = OpenAI(api_key=API_KEY)
else:
    client = None

# Context window settings
MAX_HISTORY_MESSAGES = 20  # Maximum messages to keep in history
DEFAULT_MAX_TOKENS = 3000  # Maximum tokens for context (leaves room for response)
ESTIMATED_TOKENS_PER_WORD = 1.3  # Rough estimate for English

# Agent personality settings
AGENT_NAME = "Assistant"
AGENT_PERSONALITY = """You are a helpful, friendly, and engaging conversational AI.
You maintain context across the conversation and remember important
details the user shares. You ask follow-up questions to better understand
their needs and provide personalized responses."""


# ============================================
# Dialogue Act Recognition
# ============================================

class DialogueAct(Enum):
    """Types of dialogue acts for understanding conversation flow."""
    GREETING = "greeting"
    QUESTION = "question"
    ANSWER = "answer"
    STATEMENT = "statement"
    CLARIFICATION = "clarification"
    CONFIRMATION = "confirmation"
    GOODBYE = "goodbye"
    COMMAND = "command"


@dataclass
class RecognizedUtterance:
    """A classified utterance with metadata."""
    text: str
    act: DialogueAct
    confidence: float = 1.0
    extracted_entities: List[str] = field(default_factory=list)


def recognize_dialogue_act(text: str) -> RecognizedUtterance:
    """
    Simple rule-based dialogue act recognition.
    
    In production, you'd use a trained classifier or LLM for this.
    This implementation uses keyword matching as a simple demo.
    
    Args:
        text: The user's message
    
    Returns:
        RecognizedUtterance with classified act
    """
    text_lower = text.lower().strip()
    
    # Greetings
    greeting_keywords = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening"]
    if any(text_lower.startswith(g) for g in greeting_keywords):
        return RecognizedUtterance(text, DialogueAct.GREETING)
    
    # Goodbyes
    goodbye_keywords = ["bye", "goodbye", "see you", "talk later", "goodnight"]
    if any(g in text_lower for g in goodbye_keywords):
        return RecognizedUtterance(text, DialogueAct.GOODBYE)
    
    # Questions (contain question words)
    question_keywords = ["who", "what", "where", "when", "why", "how", "?", "could you", "would you", "can you", "should I", "will you"]
    if any(k in text_lower for k in question_keywords):
        return RecognizedUtterance(text, DialogueAct.QUESTION)
    
    # Confirmations
    confirm_keywords = ["yes", "yeah", "sure", "okay", "ok", "right", "correct", "exactly", "that sounds good", "sounds good"]
    if any(c in text_lower for c in confirm_keywords):
        return RecognizedUtterance(text, DialogueAct.CONFIRMATION)
    
    # Clarification requests
    clarify_keywords = ["what do you mean", "i don't understand", "could you explain", "can you clarify", "repeat", "say again"]
    if any(c in text_lower for c in clarify_keywords):
        return RecognizedUtterance(text, DialogueAct.CLARIFICATION)
    
    # Commands
    command_keywords = ["show me", "tell me", "give me", "find", "search", "create", "make", "do", "execute"]
    if any(c in text_lower.split()[0:2] for c in [["show", "me"], ["tell", "me"], ["give", "me"]]):
        if any(c in text_lower for c in command_keywords):
            return RecognizedUtterance(text, DialogueAct.COMMAND)
    
    # Default to statement
    return RecognizedUtterance(text, DialogueAct.STATEMENT)


# ============================================
# Token Estimation
# ============================================

def estimate_token_count(text: str) -> int:
    """
    Estimate the number of tokens in a text string.
    
    This is a rough approximation. In production, you'd use
    tiktoken or the actual tokenizer for the model being used.
    
    Args:
        text: The text to estimate tokens for
    
    Returns:
        Estimated token count
    """
    # Rough estimate: ~1.3 tokens per word for English
    words = text.split()
    return int(len(words) * ESTIMATED_TOKENS_PER_WORD)


def estimate_message_tokens(message: Dict[str, str]) -> int:
    """
    Estimate tokens for a message including role overhead.
    
    Messages have overhead for the role designation, roughly:
    - role field: ~4 tokens
    - content field: depends on text length
    
    Args:
        message: Dict with 'role' and 'content' keys
    
    Returns:
        Estimated token count
    """
    base_overhead = 4  # For role, etc.
    content_tokens = estimate_token_count(message.get("content", ""))
    return base_overhead + content_tokens


# ============================================
# Conversation Manager with Sliding Window
# ============================================

class ConversationManager:
    """
    Manages conversation history with a sliding window approach.
    
    Key features:
    - Keeps the most recent N messages (configurable)
    - Estimates token count to stay within limits
    - Provides clean context for the LLM
    - Tracks conversation metadata
    
    The sliding window ensures we always have recent context
    while preventing unbounded memory growth.
    """
    
    def __init__(
        self,
        max_messages: int = MAX_HISTORY_MESSAGES,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        system_prompt: Optional[str] = None
    ):
        """
        Initialize the conversation manager.
        
        Args:
            max_messages: Maximum number of messages to keep
            max_tokens: Maximum estimated tokens for context
            system_prompt: Optional custom system prompt
        """
        self.messages: List[Dict[str, str]] = []
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        
        # Set up system prompt
        if system_prompt:
            self.set_system_prompt(system_prompt)
        
        # Conversation metadata
        self.metadata = {
            "started_at": time.time(),
            "turn_count": 0,
            "user_name": None,
            "topic": None,
        }
    
    def set_system_prompt(self, prompt: str):
        """Set or update the system prompt."""
        # Remove existing system prompt if any
        self.messages = [m for m in self.messages if m.get("role") != "system"]
        
        # Add at the beginning
        self.messages.insert(0, {"role": "system", "content": prompt})
    
    def add_user_message(self, content: str):
        """
        Add a user message to the conversation.
        
        Args:
            content: The user's message text
        """
        self.messages.append({"role": "user", "content": content})
        self._trim_history()
        self.metadata["turn_count"] += 1
    
    def add_assistant_message(self, content: str):
        """
        Add an assistant message to the conversation.
        
        Args:
            content: The assistant's response text
        """
        self.messages.append({"role": "assistant", "content": content})
        self._trim_history()
    
    def _trim_history(self):
        """
        Trim conversation history to stay within limits.
        
        Applies both message count and token limits.
        System prompt is always kept.
        """
        if not self.messages:
            return
        
        # Separate system prompt from conversation
        system_msg = self.messages[0] if self.messages[0].get("role") == "system" else None
        conversation = self.messages[1:] if system_msg else self.messages
        
        # Trim by message count first
        if len(conversation) > self.max_messages:
            conversation = conversation[-self.max_messages:]
        
        # Trim by token count
        while self._estimate_total_tokens(conversation) > self.max_tokens and len(conversation) > 2:
            conversation = conversation[1:]  # Remove oldest
        
        # Reconstruct messages
        self.messages = ([system_msg] if system_msg else []) + conversation
    
    def _estimate_total_tokens(self, messages: List[Dict[str, str]]) -> int:
        """Estimate total tokens for a list of messages."""
        return sum(estimate_message_tokens(m) for m in messages)
    
    def get_context(self) -> List[Dict[str, str]]:
        """
        Get the conversation context for the LLM.
        
        Returns:
            List of messages with system prompt and recent conversation
        """
        return self.messages.copy()
    
    def get_turn_count(self) -> int:
        """Get the number of conversation turns."""
        return self.metadata["turn_count"]
    
    def get_summary(self) -> Dict:
        """
        Get a summary of the conversation so far.
        
        Useful for debugging or displaying to users.
        """
        return {
            "turn_count": self.metadata["turn_count"],
            "message_count": len(self.messages),
            "estimated_tokens": self._estimate_total_tokens(self.messages),
            "duration_seconds": time.time() - self.metadata["started_at"]
        }
    
    def clear(self):
        """Clear all conversation history except system prompt."""
        system_msg = self.messages[0] if self.messages and self.messages[0].get("role") == "system" else None
        self.messages = [system_msg] if system_msg else []
        self.metadata["turn_count"] = 0


# ============================================
# Conversational Agent
# ============================================

class ConversationalAgent:
    """
    A conversational AI agent with proper context management.
    
    This agent:
    1. Maintains conversation history with sliding window
    2. Recognizes dialogue acts for better responses
    3. Provides coherent multi-turn conversations
    4. Tracks conversation metadata
    
    Usage:
        agent = ConversationalAgent()
        response = agent.chat("Hello!")
        response = agent.chat("My name is Alice")
        response = agent.chat("What's my name?")  # Will remember "Alice"
    """
    
    def __init__(
        self,
        personality: str = AGENT_PERSONALITY,
        name: str = AGENT_NAME,
        max_history: int = MAX_HISTORY_MESSAGES
    ):
        """
        Initialize the conversational agent.
        
        Args:
            personality: The agent's personality/behavior description
            name: The agent's name
            max_history: Maximum messages to remember
        """
        self.name = name
        self.conversation = ConversationManager(
            max_messages=max_history,
            system_prompt=personality
        )
    
    def chat(self, user_message: str) -> Tuple[str, RecognizedUtterance]:
        """
        Process a user message and return the agent's response.
        
        Args:
            user_message: The user's input text
        
        Returns:
            Tuple of (response_text, recognized_dialogue_act)
        """
        # Recognize the dialogue act
        utterance = recognize_dialogue_act(user_message)
        
        # Add user message to conversation
        self.conversation.add_user_message(user_message)
        
        # Check for special commands
        response_text = self._handle_special_commands(user_message)
        
        if response_text:
            self.conversation.add_assistant_message(response_text)
            return response_text, utterance
        
        # Get response from LLM
        if client:
            response_text = self._call_llm()
        else:
            response_text = self._demo_response(user_message, utterance)
        
        # Add response to conversation
        self.conversation.add_assistant_message(response_text)
        
        return response_text, utterance
    
    def _call_llm(self) -> str:
        """Call the LLM with current conversation context."""
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=self.conversation.get_context(),
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"I apologize, but I encountered an error: {str(e)}"
    
    def _demo_response(self, user_message: str, utterance: RecognizedUtterance) -> str:
        """Generate demo responses without API key."""
        text_lower = user_message.lower().strip()
        
        # Handle different dialogue acts
        if utterance.act == DialogueAct.GREETING:
            responses = [
                f"Hello! 👋 I'm {self.name}, nice to meet you!",
                "Hey there! How can I help you today?",
                "Hi! Great to chat with you. What would you like to discuss?",
            ]
            return responses[self.conversation.get_turn_count() % len(responses)]
        
        if utterance.act == DialogueAct.GOODBYE:
            return "Goodbye! It was great chatting with you. Feel free to come back anytime!"
        
        if utterance.act == DialogueAct.QUESTION:
            # Questions need actual answers
            if "name" in text_lower and "my" in text_lower:
                return "I'd be happy to know more about you! Feel free to tell me your name."
            return f"Great question! That's something I can help you explore. What particular aspect are you most interested in?"
        
        if utterance.act == DialogueAct.CONFIRMATION:
            return "Perfect! Let's continue with that. Is there anything specific you'd like to add or change?"
        
        if utterance.act == DialogueAct.CLARIFICATION:
            return "Of course, let me clarify. I'm here to help, so feel free to ask follow-up questions!"
        
        # Statement - engage with the content
        responses = [
            f"I appreciate you sharing that with me. Would you like to tell me more?",
            f"That's interesting! I'd love to hear more about your thoughts on this.",
            f"Thanks for telling me. How does this relate to what we're working on?",
        ]
        return responses[self.conversation.get_turn_count() % len(responses)]
    
    def _handle_special_commands(self, message: str) -> Optional[str]:
        """Handle special commands like 'clear', 'help', etc."""
        cmd = message.lower().strip()
        
        if cmd in ["clear", "reset", "start over", "/clear"]:
            self.conversation.clear()
            return f"Conversation cleared! I'm ready for a fresh start. How can I help you?"
        
        if cmd in ["help", "/help", "what can you do"]:
            return f"""I'm {self.name}, a conversational AI assistant. Here's what I can do:

• Have natural, multi-turn conversations
• Remember context within our chat
• Help with questions, brainstorming, writing, and more
• Explain complex topics in simple terms

Just chat with me naturally! Type 'clear' to start a fresh conversation."""
        
        if cmd in ["who are you", "/whoami"]:
            return f"I'm {self.name}, a conversational AI built for this tutorial. I'm here to help you explore AI concepts through dialogue!"
        
        return None
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        return self.conversation.get_context()
    
    def get_stats(self) -> Dict:
        """Get conversation statistics."""
        return self.conversation.get_summary()


# ============================================
# Interactive Chat Demo
# ============================================

def demo_conversation():
    """Demonstrate the conversational agent."""
    print("=" * 60)
    print("💬 Conversational Agent - Chapter 9 Demo")
    print("=" * 60)
    print()
    
    agent = ConversationalAgent()
    
    # Sample conversation to demonstrate context
    sample_exchanges = [
        ("Hello! My name is Alex.", "Hi Alex! Nice to meet you. I'm an AI assistant. What would you like to talk about today?"),
        ("I'm planning a trip to Japan next spring.", "That sounds exciting! Japan in spring is beautiful, especially during cherry blossom season. When exactly were you thinking of going?"),
        ("Maybe late March or early April.", "Great timing! Late March to early April is typically the cherry blossom (sakura) season. Which cities were you considering visiting?"),
        ("Probably Tokyo and Kyoto.", "Excellent choices! Tokyo has modern attractions and great food, while Kyoto offers traditional temples and gardens. How long were you planning to stay?"),
    ]
    
    print("Sample conversation showing context maintenance:\n")
    print("-" * 60)
    
    for user_msg, expected_response in sample_exchanges:
        print(f"👤 User: {user_msg}")
        response, _ = agent.chat(user_msg)
        print(f"🤖 {agent.name}: {response}")
        print()
    
    # Show that the agent remembers
    print("-" * 60)
    print("\nTesting context retention:")
    response, _ = agent.chat("What is my name?")
    print(f"👤 User: What is my name?")
    print(f"🤖 {agent.name}: {response}")
    
    # Show conversation stats
    stats = agent.get_stats()
    print(f"\n📊 Conversation Stats:")
    print(f"   Turns: {stats['turn_count']}")
    print(f"   Messages: {stats['message_count']}")
    print(f"   Est. tokens: {stats['estimated_tokens']}")


def interactive_chat():
    """Run an interactive chat loop."""
    print("\n" + "=" * 60)
    print("💬 Interactive Chat Mode")
    print("=" * 60)
    print()
    print("Type 'clear' to reset the conversation.")
    print("Type 'quit' to exit.")
    print()
    
    agent = ConversationalAgent()
    
    while True:
        user_input = input("👤 You: ").strip()
        
        if user_input.lower() in ["quit", "exit", "q"]:
            print(f"\n🤖 {agent.name}: Goodbye! It was great chatting with you!")
            break
        
        if not user_input:
            continue
        
        response, utterance = agent.chat(user_input)
        print(f"\n🤖 {agent.name}: {response}\n")


# ============================================
# conversational_agent - The main function for this chapter
# ============================================

def conversational_agent(message: str, context: List[Dict[str, str]] = None) -> str:
    """
    Conversational Agent - maintains context across multiple turns.
    Uses sliding window of last N messages for context.
    
    Args:
        message: User's message
        context: List of previous conversation messages
    
    Returns:
        Agent response with context awareness
    """
    if context is None:
        context = []
    
    # Recognize dialogue act
    utterance = recognize_dialogue_act(message)
    
    # Create agent
    agent = ConversationalAgent()
    
    # Add context messages if any
    for ctx_msg in context[-5:]:
        agent.conversation.add_message(ctx_msg.get("role", "user"), ctx_msg.get("content", ""))
    
    # Get response
    response, act = agent.chat(message)
    
    return f"[Dialogue Act: {act.act.value}]\n\n{response}"


# ============================================
# Run the Agent
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        result = conversational_agent(message)
        print(result)
    else:
        print("""
╔═══════════════════════════════════════════════════════════╗
║  Chapter 9: Conversational Agent                            ║
║                                                           ║
║  This chapter demonstrates:                                ║
║  1. Sliding window context management                      ║
║  2. Dialogue act recognition                               ║
║  3. Multi-turn conversation coherence                      ║
║  4. Token-aware history trimming                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
        
        # Run demo
        demo_conversation()
        
        # Interactive mode
        print("\n" + "="*60)
        response = input("\nRun interactive chat? (y/n): ").strip().lower()
        if response == 'y':
            interactive_chat()
