# Chapter 9: Conversational Agent

> **Difficulty:** ⭐⭐ Intermediate  
> **Status:** ✅ Ready  
> **Estimated Time:** 40 minutes  

## 🎯 Overview

In this chapter, you'll build a **Conversational Agent** — an AI system designed for natural, multi-turn dialogue. Unlike single-shot Q&A, conversational agents need to maintain context, understand dialogue flow, manage turn-taking, and deliver consistent experiences across extended conversations.

This is the architecture behind ChatGPT, Claude, Google Assistant, and any AI system that needs to hold a coherent conversation rather than just answering isolated questions.

## 🧠 What You'll Learn

- How conversation context differs from simple history
- Building a sliding window context manager
- Managing dialogue acts (questions, answers, follow-ups)
- Implementing conversation flow and coherence
- Handling topic shifts gracefully
- Building personality and consistency into conversations

---

## 📚 Theory Section: How Conversational AI Works

### The Problem: Conversations Are Not Single-Shot

Human conversation is fundamentally different from isolated Q&A:

| Aspect | Single Q&A | Conversation |
|--------|-----------|--------------|
| **Context** | No memory | Must remember earlier turns |
| **Coherence** | Each question standalone | Follows topic, handles shifts |
| **Turn-taking** | One question → One answer | Back-and-forth dialogue |
| **Implicature** | Explicit questions only | Must infer intent from context |
| **Coreference** | Not needed | Must track "he", "it", "that" |

### The Context Window Problem

LLMs have a fixed context window (e.g., GPT-4: 128K tokens). If your conversation has 10,000 turns of history, you can't fit it all in one API call. You need strategies:

```
┌─────────────────────────────────────────────────────────────────────┐
│                 Context Management Strategies                        │
│                                                                      │
│  Strategy 1: Sliding Window                                          │
│  ─────────────────────────────────────────────────────────────────  │
│  History: [Turn 1][Turn 2][Turn 3][Turn 4][Turn 5][Turn 6]...      │
│           Keep: [      Last 10 turns                       ]         │
│           Drop: [Turn 1...Turn 5                           ]        │
│                                                                      │
│  Strategy 2: Summarization                                           │
│  ─────────────────────────────────────────────────────────────────  │
│  History: [Turn 1-100] ──(summarize)──→ [Summary] + [Last 5 turns]  │
│                                                                      │
│  Strategy 3: Semantic Memory (Ch 7)                                  │
│  ─────────────────────────────────────────────────────────────────  │
│  History: [All turns stored as embeddings]                            │
│  Query: "What did user say about their name?"                        │
│  Retrieve: [Turn 5: "My name is Alice", Turn 47: "Remember me?"]     │
│                                                                      │
│  Strategy 4: Priority-Based                                           │
│  ─────────────────────────────────────────────────────────────────  │
│  Always include: [System prompt] + [User profile] + [Recent turns]  │
│  Conditionally include: [Topic-specific context] + [Task context]     │
└─────────────────────────────────────────────────────────────────────┘
```

### Dialogue Acts and Turn-Taking

Every conversational turn has a **dialogue act** — the function it serves:

| Dialogue Act | Description | Example |
|-------------|-------------|---------|
| **Question** | Seeking information | "What's the weather?" |
| **Answer** | Providing requested info | "It's sunny and 72°F" |
| **Follow-up** | Clarifying or extending | "Will it stay sunny?" |
| **Greeting** | Opening conversation | "Hi, how are you?" |
| **Closing** | Ending conversation | "Thanks, goodbye!" |
| **Acknowledgment** | Confirming receipt | "Got it!" |
| **Clarification** | Asking for explanation | "What do you mean?" |
| **Confirmation** | Agreeing to something | "Yes, that's right" |
| **Rephrase** | Restating for clarity | "So you're saying..." |

Understanding dialogue acts helps the agent respond appropriately:

```python
def classify_dialogue_act(message: str) -> str:
    """Classify what kind of turn this is."""
    message_lower = message.lower().strip()
    
    question_starts = ['who', 'what', 'where', 'when', 'why', 'how', 'is ', 'can ', 'do ', 'does ']
    if any(message_lower.startswith(q) for q in question_starts) or message.endswith('?'):
        return "question"
    
    greeting_words = ['hi', 'hello', 'hey', 'good morning', 'good afternoon']
    if any(message_lower.startswith(g) for g in greeting_words):
        return "greeting"
    
    # ... more patterns
    
    return "statement"  # Default
```

### Building Conversational Flow

A good conversational agent:

1. **References back** — Uses pronouns and references to earlier topics
2. **Tracks topics** — Knows what the current subject is
3. **Handles topic shifts** — Transitions smoothly when the user changes subject
4. **Maintains persona** — Consistent personality and tone
5. **Shows empathy** — Responds to emotional content appropriately

```python
class ConversationManager:
    def __init__(self, max_history=10):
        self.messages = []  # Full conversation history
        self.max_history = max_history
        self.current_topic = None
        self.user_profile = {}  # Facts learned about the user
        self.conversation_acts = []  # Track dialogue acts
    
    def add_turn(self, role, content):
        """Add a turn and update metadata."""
        self.messages.append({"role": role, "content": content})
        
        # Update current topic
        self.current_topic = self.extract_topic(content)
        
        # Classify dialogue act
        act = self.classify_dialogue_act(content)
        self.conversation_acts.append(act)
        
        # Extract user facts
        self.extract_facts(role, content)
        
        # Trim if over limit
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
```

### Context Building for LLM

When sending to the LLM, you need to build a context that includes:

```python
def build_context(manager: ConversationManager) -> List[Dict]:
    """Build the messages list for an LLM call."""
    messages = []
    
    # 1. System prompt (always first)
    messages.append({
        "role": "system",
        "content": f"""You are a helpful, conversational AI assistant.
        
User profile (things they've told you):
{format_user_profile(manager.user_profile)}

Current topic: {manager.current_topic or 'general conversation'}
"""
    })
    
    # 2. Conversation history (trimmed)
    for msg in manager.messages[-manager.max_history:]:
        messages.append(msg)
    
    return messages
```

### Coherence and Topic Tracking

```python
def extract_topic(text: str) -> str:
    """Extract the main topic of a message."""
    # Simple approach: first few significant words
    words = text.lower().split()
    # Filter out common stop words
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'i', 'you', 'it', 'to', 'of'}
    significant = [w for w in words if w not in stop_words][:5]
    return ' '.join(significant) if significant else None

def detect_topic_shift(old_topic, new_message):
    """Detect if the conversation has shifted topics."""
    new_topic = extract_topic(new_message)
    if new_topic and old_topic:
        # Simple check: are topics different?
        old_words = set(old_topic.split())
        new_words = set(new_topic.split())
        overlap = old_words.intersection(new_words)
        if len(overlap) < len(old_words) * 0.3:  # Less than 30% overlap
            return True, new_topic
    return False, new_topic
```

### Turn-Taking Signals

| Signal | Meaning | Agent Response |
|--------|---------|----------------|
| Question mark | User wants info | Answer the question |
| Follow-up phrase | User wants clarification | Clarify or elaborate |
| "Actually..." | User is correcting | Acknowledge and adapt |
| Topic change | User shifted | Acknowledge shift, follow |
| Silence | User waiting | Prompt or check in |
| Emotional words | User has feelings | Show empathy |

---

## 📖 The Code Explained (Line-by-Line)

### 1. Conversation Manager

```python
class ConversationManager:
    """
    Manages conversation history and context for a conversational agent.
    
    Features:
    - Sliding window context (keeps last N messages)
    - User profile (learns facts about the user)
    - Topic tracking
    - Token estimation
    """
    
    def __init__(self, max_history=10):
        self.messages = []
        self.max_history = max_history
        self.user_profile = {}  # Facts about the user
        self.current_topic = None
    
    def add(self, role: str, content: str):
        """
        Add a message to the conversation.
        
        Args:
            role: "user" or "assistant"
            content: The message text
        """
        self.messages.append({"role": role, "content": content})
        
        # Update user profile if user said something
        if role == "user":
            self.update_profile(content)
        
        # Trim to max history
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
```

### 2. Context Building with Token Estimation

```python
def estimate_tokens(text: str) -> int:
    """
    Rough estimation of tokens in text.
    
    A rough rule: 1 token ≈ 4 characters in English.
    For more accuracy, use tiktoken library.
    """
    return len(text) // 4

def build_context(
    messages: List[Dict],
    max_tokens: int = 2000
) -> List[Dict]:
    """
    Build context while staying within token limit.
    
    Starts from the newest messages and works backwards,
    adding them until we hit the token limit.
    """
    context = []
    total_tokens = 0
    
    # Add messages from newest to oldest
    for msg in reversed(messages):
        msg_tokens = estimate_tokens(msg["content"])
        
        # Would adding this message exceed our limit?
        if total_tokens + msg_tokens > max_tokens:
            break
        
        # Prepend (so order is oldest to newest)
        context.insert(0, msg)
        total_tokens += msg_tokens
    
    return context
```

### 3. Dialogue Act Recognition

```python
DIALOGUE_ACTS = {
    "question": ["who", "what", "where", "when", "why", "how", "?"],
    "greeting": ["hi", "hello", "hey", "good morning", "good evening"],
    "closing": ["thanks", "thank you", "bye", "goodbye", "that's all"],
    "acknowledgment": ["ok", "okay", "got it", "sure", "yes", "right"],
    "clarification": ["could you", "would you", "can you", "please explain"],
}

def classify_dialogue_act(text: str) -> str:
    """Classify the dialogue act of a message."""
    text_lower = text.lower().strip()
    
    for act, patterns in DIALOGUE_ACTS.items():
        for pattern in patterns:
            if text_lower.startswith(pattern) or pattern in text_lower:
                return act
    
    return "statement"

def generate_response_based_on_act(act: str, message: str) -> str:
    """Generate responses tailored to the dialogue act."""
    responses = {
        "greeting": "Hello! How can I help you today?",
        "question": None,  # Let LLM handle questions normally
        "closing": "You're welcome! Feel free to ask if you need anything else.",
        "acknowledgment": "Great! What would you like to do next?",
        "clarification": "Of course! Let me explain that in more detail.",
    }
    
    return responses.get(act)
```

### 4. Conversational Agent with Memory

```python
class ConversationalAgent:
    """
    A conversational AI agent with context management.
    """
    
    def __init__(self, system_prompt=None):
        self.manager = ConversationManager(max_history=10)
        self.system_prompt = system_prompt or """You are a helpful, 
        conversational AI assistant. Be friendly, concise, and helpful."""
    
    def chat(self, user_message: str) -> str:
        """Process a user message and return a response."""
        # Add user message to history
        self.manager.add("user", user_message)
        
        # Build context for LLM
        messages = [
            {"role": "system", "content": self.build_system_prompt()}
        ]
        
        # Add conversation history
        context = build_context(self.manager.messages)
        messages.extend(context)
        
        # Get response
        if not client:
            response = self._demo_response(user_message)
        else:
            response_obj = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            response = response_obj.choices[0].message.content
        
        # Add assistant response to history
        self.manager.add("assistant", response)
        
        return response
    
    def build_system_prompt(self) -> str:
        """Build the system prompt with user profile."""
        prompt = self.system_prompt
        
        if self.manager.user_profile:
            profile_text = "\n".join(
                f"- {key}: {value}" 
                for key, value in self.manager.user_profile.items()
            )
            prompt += f"\n\nUser profile:\n{profile_text}"
        
        return prompt
```

---

## 🔧 Key Concepts

### Conversation Flow Patterns

```python
# Pattern 1: Question → Answer
user: "What's the weather?"
assistant: "It's sunny and 72°F today."

# Pattern 2: Follow-up question
user: "Will it stay sunny?"
assistant: "Yes, the forecast shows sunny skies all day."

# Pattern 3: Topic shift with acknowledgment
user: "By the way, do you know any good restaurants?"
assistant: "Sure! What type of cuisine are you in the mood for?"

# Pattern 4: User correction
user: "Actually, I meant the Italian place on Main St."
assistant: "Ah, my mistake! La Bella Italia has great pasta."

# Pattern 5: Multi-turn task completion
user: "Book me a flight to NYC"
assistant: "What dates were you thinking?"
user: "Next Friday to Sunday"
assistant: "One moment, let me search..."
```

### Handling Topic Shifts

```python
def handle_topic_shift(manager: ConversationManager, new_topic: str):
    """Handle smooth transitions between topics."""
    old_topic = manager.current_topic
    
    # Decide how to acknowledge the shift
    if old_topic and old_topic != new_topic:
        # Acknowledge the shift naturally
        acknowledgment = random.choice([
            "Sure, ",
            "Got it, ",
            "Okay, switching to ",
            "No problem, about "
        ])
        # The LLM will incorporate this into the response
    else:
        acknowledgment = ""
    
    return acknowledgment
```

### Personality Consistency

```python
class ConversationalPersona:
    """Define a consistent personality for the agent."""
    
    def __init__(
        self,
        name: str = "Assistant",
        tone: str = "friendly",  # friendly, professional, casual, formal
        verbose: bool = True,    # short vs. detailed responses
        humor: float = 0.3,       # 0.0 = serious, 1.0 = very humorous
    ):
        self.name = name
        self.tone = tone
        self.verbose = verbose
        self.humor = humor
    
    def get_system_prompt(self) -> str:
        """Generate system prompt for this persona."""
        prompt = f"You are {self.name}, a"
        
        if self.tone == "friendly":
            prompt += " warm and approachable"
        elif self.tone == "professional":
            prompt += " knowledgeable and precise"
        elif self.tone == "casual":
            prompt += " laid-back and conversational"
        
        prompt += f" AI assistant. "
        
        if not self.verbose:
            prompt += "Keep responses concise and to the point. "
        
        if self.humor > 0.5:
            prompt += "Feel free to add light humor when appropriate."
        
        return prompt
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai
```

### 2. Set Your API Key

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Conversational Agent

```bash
python code.py
```

### 4. Try It Out

```
🤖 Conversational Agent - Chapter 9 Demo
=========================================

You: Hi! I need help planning a trip
🤖: That sounds exciting! I'd love to help you plan your trip. Where are you thinking of going?

You: Maybe Japan
🤖: Great choice! Japan has so much to offer — from Tokyo's vibrant culture to Kyoto's ancient temples. When were you thinking of traveling, and for how long?

You: Around April, for about 10 days
🤖: Perfect timing! April is cherry blossom season in Japan — absolutely beautiful. Let me help you plan a 10-day itinerary...

[Conversation continues naturally with context maintained]
```

---

## 🎯 Exercises

### Exercise 1: Add Emotion Detection (Easy)
**Goal:** Detect the emotional tone of user messages.

```python
EMOTION_KEYWORDS = {
    "happy": ["great", "awesome", "love", "amazing", "😊", "🎉"],
    "sad": ["unfortunately", "sad", "upset", "depressed", "😢"],
    "frustrated": ["annoying", "frustrating", "can't", "won't", "impossible"],
    "excited": ["can't wait", "so excited", "amazing", "incredible", "🎊"],
}

def detect_emotion(text: str) -> str:
    """Detect the emotional tone of a message."""
    text_lower = text.lower()
    for emotion, keywords in EMOTION_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return emotion
    return "neutral"
```

### Exercise 2: Build a Slot-Filling Conversation (Medium)
**Goal:** Collect structured information across multiple turns.

```python
class SlotFillingAgent:
    """Agent that collects information over multiple turns."""
    
    def __init__(self, required_slots):
        self.required_slots = required_slots  # e.g., ["date", "time", "location"]
        self.slots = {}
        self.current_slot = None
    
    def process(self, user_message: str) -> Tuple[str, bool]:
        """
        Process a message and fill slots.
        
        Returns:
            (response, is_complete)
        """
        # Check if user provided info for current slot
        if self.current_slot:
            value = self.extract_value(user_message, self.current_slot)
            if value:
                self.slots[self.current_slot] = value
                self.current_slot = self.get_next_slot()
        
        # Ask for next unfilled slot
        if self.current_slot:
            return self.ask_for_slot(self.current_slot), False
        
        return "All slots filled!", True
```

### Exercise 3: Add Conversation Summary (Medium)
**Goal:** Summarize long conversations for context.

```python
def summarize_conversation(messages: List[Dict]) -> str:
    """Summarize a long conversation into key points."""
    if not client:
        return "Summary unavailable (no API key)"
    
    # Format messages for summarization
    conv_text = "\n".join(
        f"{m['role']}: {m['content']}" for m in messages
    )
    
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{
            "role": "user",
            "content": f"""Summarize this conversation, noting:
1. Main topics discussed
2. Key information shared
3. Any tasks or follow-ups

Conversation:
{conv_text[:4000]}

Summary:"""
        }]
    )
    return response.choices[0].message.content
```

### Exercise 4: Build a Multi-Agent Debate (Hard)
**Goal:** Two agents debate a topic, with a moderator.

```python
def debate(topic: str, agent_a_prompt: str, agent_b_prompt: str):
    """Run a debate between two agents."""
    agent_a = ConversationalAgent(system_prompt=agent_a_prompt)
    agent_b = ConversationalAgent(system_prompt=agent_b_prompt)
    
    moderator = "You are a debate moderator. Keep things civil and on-topic."
    
    for round in range(3):
        # Agent A makes argument
        a_response = agent_a.chat(f"Argue your position on: {topic}")
        
        # Agent B responds
        b_response = agent_b.chat(f"Counter the following argument: {a_response}")
        
        # Moderator evaluates
        yield {"round": round + 1, "a": a_response, "b": b_response}
```

### Exercise 5: Add Persistence (Hard)
**Goal:** Save and resume conversations.

```python
import json
from datetime import datetime

def save_conversation(manager: ConversationManager, filepath: str):
    """Save conversation to a JSON file."""
    data = {
        "messages": manager.messages,
        "user_profile": manager.user_profile,
        "saved_at": datetime.now().isoformat()
    }
    with open(filepath, 'w') as f:
        json.dump(data, f)

def load_conversation(filepath: str) -> ConversationManager:
    """Load a conversation from file."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    manager = ConversationManager()
    manager.messages = data["messages"]
    manager.user_profile = data.get("user_profile", {})
    return manager
```

---

## 🔧 Troubleshooting Guide

### Problem: Agent repeats itself

**Cause:** History is too long or context is confusing.

**Fixes:**
1. Reduce `max_history` (try 5 instead of 10)
2. Add a system prompt instruction: "Don't repeat yourself"
3. Clear conversation and start fresh

### Problem: Agent forgets important facts

**Cause:** Facts are too far back in history.

**Fixes:**
1. Increase `max_history`
2. Add facts to the system prompt
3. Use semantic memory (Ch07) to retrieve old facts

### Problem: Conversation drifts off topic

**Cause:** No topic tracking or the LLM is too creative.

**Fixes:**
1. Add explicit topic tracking
2. Add system prompt: "Stay focused on the user's current question"
3. Politely redirect when user goes off track

### Problem: Agent responds to old topics

**Cause:** Context includes old topic-related messages.

**Fixes:**
1. Clear conversation history when starting new topic
2. Use topic detection to filter context

### Problem: Very long responses

**Cause:** No max_tokens limit or verbose system prompt.

**Fixes:**
1. Set `max_tokens=200` for concise responses
2. Update system prompt: "Keep responses brief"
3. Explicitly instruct: "Answer in one sentence"

---

## 💡 Extension Ideas

### 1. Voice Conversations
Add speech-to-text and text-to-speech:

```python
import speech_recognition
import pyttsx3

def voice_chat():
    """Main loop for voice-based conversation."""
    recognizer = speech_recognition.Recognizer()
    tts = pyttsx3.init()
    
    while True:
        # Listen for user speech
        with speech_recognition.Microphone() as source:
            audio = recognizer.listen(source)
        
        # Convert to text
        text = recognizer.recognize_google(audio)
        
        # Process with conversational agent
        response = agent.chat(text)
        
        # Speak the response
        tts.say(response)
        tts.runAndWait()
```

### 2. Conversation Analytics
Track metrics on conversation quality:

```python
def analyze_conversation(manager: ConversationManager):
    """Analyze a conversation for insights."""
    return {
        "turns": len(manager.messages) // 2,
        "user_turns": sum(1 for m in manager.messages if m["role"] == "user"),
        "avg_turn_length": sum(len(m["content"]) for m in manager.messages) / len(manager.messages),
        "topics_discussed": len(set(extract_topic(m["content"]) for m in manager.messages)),
        "facts_learned": len(manager.user_profile),
    }
```

### 3. Conversation Templates
Define reusable conversation flows:

```python
class ConversationTemplate:
    """Template for structured conversations."""
    
    GREETING = "Hello! How can I help you today?"
    
    @staticmethod
    def helpdesk_template(issue: str):
        """Structured helpdesk conversation."""
        return {
            "steps": [
                {"slot": "name", "prompt": "Can I get your name please?"},
                {"slot": "issue", "prompt": "What's the issue you're experiencing?", "default": issue},
                {"slot": "urgency", "prompt": "How urgent is this?"},
                {"action": "create_ticket", "confirm": True}
            ]
        }
```

### 4. Multi-Modal Conversations
Combine text with images, files, etc.:

```python
def chat_with_attachments(manager: ConversationManager, attachments: List):
    """Handle conversation with file attachments."""
    for attachment in attachments:
        if attachment.type == "image":
            description = vision_agent(attachment.path)
            manager.messages.append({
                "role": "user", 
                "content": f"[Image: {description}]"
            })
        elif attachment.type == "document":
            text = extract_text(attachment.path)
            manager.messages.append({
                "role": "user",
                "content": f"[Document: {text[:500]}...]"
            })
```

### 5. Conversation Routing
Route conversations to appropriate handlers:

```python
def route_conversation(message: str) -> str:
    """Route to appropriate handler based on message content."""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["order", "purchase", "buy"]):
        return "sales_handler"
    elif any(word in message_lower for word in ["problem", "issue", "broken"]):
        return "support_handler"
    elif any(word in message_lower for word in ["refund", "return"]):
        return "returns_handler"
    else:
        return "general_handler"
```

---

## 🌍 Real-World Use Cases

### 1. Customer Service Chatbots
Companies like Intercom, Zendesk, and Drift use conversational AI for:
- Answering FAQs instantly
- Routing to human agents for complex issues
- Collecting issue information before handoff
- Following up after resolution

### 2. Therapy and Mental Health
Apps like Woebot and Wysa:
- Check in with users daily
- Use CBT techniques to guide conversations
- Detect emotional distress and escalate
- Maintain long-term therapeutic relationship

### 3. Personal Shopping Assistants
Style advisors like those in e-commerce:
- Ask about preferences and occasions
- Show relevant products
- Compare options
- Guide purchase decisions

### 4. Educational Tutors
AI tutors in EdTech:
- Ask questions to assess understanding
- Provide explanations at appropriate level
- Give feedback on practice problems
- Track progress over time

### 5. Voice Assistants
Siri, Alexa, Google Assistant:
- Handle spoken commands
- Disambiguate unclear requests
- Multi-turn task completion
- Personalize based on user history

---

## 📚 Further Reading

- [Dialogue Systems (Stanford CS224s)](https://web.stanford.edu/class/cs224s/) — Academic course on conversational AI
- [Rasa Documentation](https://rasa.com/docs/rasa/) — Open-source conversational AI framework
- [DialoGPT](https://arxiv.org/abs/2004.13067) — Large-scale conversational model
- [BlenderBot](https://ai.facebook.com/blog/blenderbot-2-a2-2-years-of-open-source-ai-conversation-research/) — Meta's conversational AI
- [CMU Chatbot Tutorial](https://github.com/Asgardi/chatbot-tutorials) — Practical chatbot development
- [Personality Prompts for LLMs](https://arxiv.org/abs/2305.09565) — Making LLMs more personable

---

## 🚢 Next Steps

Now that you can build conversational agents, consider adding:

1. **Memory** — Remember facts across sessions (Ch07)
2. **Tools** — Give the agent abilities to act (Ch02)
3. **Workflows** — Chain multi-step tasks (Ch08)
4. **Autonomous agents** — Let the agent decide what to do (Ch10)
5. **Multi-modal** — Handle images and documents in conversation (Ch06)

---

**[← Back to Main README](../README.md) | [Chapter 10: Autonomous Decision Agent →](../10-autonomous-agent/)**

**[← Previous Chapter](../08-workflow-agent/README.md) | [Next Chapter →](../10-autonomous-agent/README.md)**
