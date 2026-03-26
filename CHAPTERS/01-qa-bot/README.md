# Chapter 1: Simple Q&A Bot

**Difficulty:** ⭐ Beginner  
**Status:** ✅ Ready  
**Time to Complete:** ~30 minutes  

## 🎯 Overview

In this chapter, you'll build the simplest possible AI agent: a Q&A bot that takes a user's question and returns an answer from OpenAI's GPT model.

This is the foundation for everything else. Once you understand how to call the OpenAI API and handle responses, you can build increasingly sophisticated agents.

## 🧠 What You'll Learn

- How to call the OpenAI API using Python
- How to format messages for chat completions
- How to handle API responses and errors
- Basic patterns for building AI-powered applications

## 📁 Files in This Chapter

```
CHAPTERS/01-qa-bot/
├── README.md      # This file
├── demo.html      # Interactive browser demo (served by Flask)
└── code.py        # The Python implementation
```

---

## 📚 Theory Section: How LLM Chat Completion Works

### What Is an LLM?

A Large Language Model (LLM) is a neural network trained on vast amounts of text data to predict the next word (token) given all previous words in a sequence. Models like GPT-3.5 and GPT-4 have billions of parameters and learn patterns, facts, reasoning abilities, and even some world knowledge from their training data.

When you send a prompt to an LLM, you're not "querying a database" — you're doing statistical inference. The model calculates the probability distribution of what the next token should be, samples from that distribution, and repeats this process token by token until it produces a complete response.

### The Chat Completion API

OpenAI provides a **Chat Completions API** (distinct from the older Completions API) that's optimized for conversational interactions. Instead of a raw text prompt, you send a structured array of **messages**, each with a **role** and **content**:

- **`system`**: Sets the AI's personality, instructions, or context. This is like the "stage directions" for the conversation.
- **`user`**: The human's message. The model treats this as an external input.
- **`assistant`**: Previous AI responses. Including them creates conversational context.

### Why This Architecture Matters

The three-role architecture isn't just a convenient interface — it fundamentally shapes how the model generates responses:

1. **System role** establishes the "rules of engagement." The model weights instructions from the system prompt heavily because it's present in every inference call.

2. **User role** is the only way humans provide input. The model doesn't have intrinsic motivation; it responds to what the user says.

3. **Assistant role** maintains continuity. Without it, each API call is stateless — the model would have no memory of previous turns. By including assistant messages in the history, the model understands that *it* previously said certain things.

### Tokenization and Context Windows

Every LLM processes text in units called **tokens**. A token is roughly:
- 4 characters of English text, OR
- 1 Chinese character, OR
- 1 word in many Western languages

The model has a maximum **context window** — the total tokens it can process in a single API call (input + output). For GPT-3.5-turbo, this is 16,385 tokens. For GPT-4, it's typically 8,192 or 128,000 depending on the variant.

**Why this matters:** If you include too much conversation history, you might:
- Exceed the context window and get an error
- Pay for expensive tokens you didn't need
- Degrade response quality if the context becomes too noisy

### Temperature and Sampling

When generating each token, the model produces a probability distribution over all possible next tokens. **Temperature** controls how "creative" the sampling is:

| Temperature | Behavior | Use Case |
|-------------|----------|----------|
| **0.0** | Almost always picks the highest-probability token (deterministic) | Factual Q&A, code generation |
| **0.3–0.5** | Slight randomness, mostly coherent | Balanced writing |
| **0.7–1.0** | More creative, surprising choices | Storytelling, brainstorming |
| **>1.0** | Chaotic, often nonsensical | Experimental (generally avoid) |

**Top-p (nucleus) sampling** is an alternative: instead of temperature, you set `top_p` (e.g., 0.9) and the model only considers tokens from the top p% of the probability distribution.

### Cost Considerations

OpenAI charges per token. Each model has a different price:

| Model | Input Cost | Output Cost | Speed |
|-------|-----------|-------------|-------|
| **gpt-3.5-turbo** | $0.50/1M tokens | $1.50/1M tokens | ⚡⚡⚡ Fast |
| **gpt-4** | $30/1M tokens | $60/1M tokens | ⚡ Slow |
| **gpt-4-turbo** | $10/1M tokens | $30/1M tokens | ⚡⚡⚡ Fast |

A typical conversation turn might use 100–500 tokens. Always estimate before sending large prompts!

---

## 📖 The Code Explained (Line-by-Line)

### 1. Setup and Client Initialization

```python
from openai import OpenAI

client = OpenAI(api_key="your-api-key")
```

**What's happening here:**
- We import the `OpenAI` class from the official `openai` Python package.
- We instantiate a `client` object, passing in our API key.
- The client handles authentication, request construction, response parsing, and retry logic — you never interact with raw HTTP yourself.

**Key insight:** The API key is the only thing that authenticates you. Never hardcode it in source code! Use environment variables (`os.environ.get("OPENAI_API_KEY")`) or a `.env` file with `python-dotenv`.

### 2. Building the Messages Array

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Your question here"}
]
```

**Line-by-line:**
- `messages` is a Python list (array) of dictionaries.
- Each dictionary has two keys: `role` and `content`.
- The **system message** is typically first and sets the AI's persona/behavior. Without it, the model uses its default training behavior — polite, helpful, generic.
- The **user message** contains the actual human input. In a multi-turn conversation, you'd append new user/assistant pairs to this list.

**Design note:** You can include multiple messages of any role, but the last message in the array should almost always be the current user turn.

### 3. Making the API Call

```python
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    temperature=0.7,
    max_tokens=500
)
```

**Parameters explained:**
- `model`: Which LLM to use. `gpt-3.5-turbo` is fast and cheap; `gpt-4` is more capable but slower and expensive.
- `messages`: The conversation history we built above.
- `temperature`: Controls randomness (0.0 = deterministic, 1.0+ = creative). Default is 0.7 if not specified.
- `max_tokens`: Hard limit on response length. If the model wants to write more but hits this limit, it stops mid-sentence. Prevents runaway responses and unexpected costs.

**Important:** `max_tokens` is a limit, not a target. The model might use far fewer tokens than you allow.

### 4. Extracting the Response

```python
answer = response.choices[0].message.content
print(answer)
```

**Why `choices[0]`?** The API returns an array called `choices` because some advanced use cases (like function calling with multiple candidates) can return multiple possible responses. For simple chat, you always want `choices[0]` — the best/first option.

**Why `message.content`?** The response object is a structured `ChatCompletionMessage`, not a plain string. The actual text lives in the `.content` attribute.

### 5. A Complete Interactive Loop

```python
def chat():
    print("Welcome! Type 'quit' to exit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "quit":
            break
        
        messages.append({"role": "user", "content": user_input})
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages
        )
        
        assistant_message = response.choices[0].message.content
        messages.append({"role": "assistant", "content": assistant_message})
        
        print(f"🤖: {assistant_message}")
```

**The conversation memory pattern:**
1. Append user message to `messages`
2. Send the full updated list to the API
3. Extract the assistant's reply
4. Append assistant's reply back to `messages` for continuity
5. Repeat

Without step 4, each turn would be stateless. With it, the model sees the full conversation and can refer back to earlier messages.

---

## 🔧 Key Concepts Deep Dive

### Models Comparison

| Model | Context Window | Strengths | Weaknesses |
|-------|---------------|----------|------------|
| **gpt-3.5-turbo** | 16K tokens | Fast, cheap, good enough for most tasks | Limited reasoning depth |
| **gpt-4** | 8K tokens | Strong reasoning, better instruction-following | Slow, expensive |
| **gpt-4-turbo** | 128K tokens | Same as GPT-4 but faster and cheaper | Newer, less battle-tested |
| **gpt-4o** | 128K tokens | Multi-modal, fast, cost-effective | — |

### The `max_tokens` Parameter

Setting `max_tokens` correctly is both an art and a science:

```python
# Short answer expected
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    max_tokens=50  # ~37 words max
)

# Detailed explanation expected
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    max_tokens=2000  # ~1500 words max
)
```

**Rule of thumb:** Set it higher than you expect to need, but not so high that runaway responses become a cost risk.

### Error Handling

```python
try:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages
    )
except openai.RateLimitError:
    print("Rate limit exceeded. Waiting...")
    time.sleep(5)
except openai.AuthenticationError:
    print("Invalid API key!")
except openai.APIError as e:
    print(f"API error: {e}")
```

**Common errors:**
- `AuthenticationError`: Wrong or missing API key
- `RateLimitError`: Too many requests; wait and retry
- `APIError`: Generic server-side error; usually transient
- `InvalidRequestError`: Malformed request (e.g., exceeds context limit)

---

## 🎮 Live Demo

When running the Flask server (`python app.py`), visit:

```
http://localhost:5001/chapter/01
```

This opens the browser-based demo where you can chat with the Q&A bot.

---

## 🔒 Security Best Practices

### 1. Protect Your API Key

```bash
# ❌ BAD: Hardcoded key
client = OpenAI(api_key="sk-1234567890abcdef")

# ✅ GOOD: Environment variable
import os
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# ✅ BEST: .env file + python-dotenv
# .env file contains: OPENAI_API_KEY=sk-xxxxx
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
```

**Add `OPENAI_API_KEY=sk-xxxxx` to your `.env` file, then add `.env` to `.gitignore`!**

### 2. Rate Limiting

The OpenAI API enforces rate limits per minute and per day. If you hit them:

```python
import time
from openai import RateLimitError

def call_with_retry(client, messages, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages
            )
        except RateLimitError:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)  # Exponential backoff
```

### 3. Cost Monitoring

```python
# Check your usage after each call (rough estimate)
prompt_tokens = response.usage.prompt_tokens
completion_tokens = response.usage.completion_tokens
total_tokens = response.usage.total_tokens

# Cost estimate (gpt-3.5-turbo)
cost = (prompt_tokens * 0.5 + completion_tokens * 1.5) / 1_000_000
print(f"Estimated cost: ${cost:.6f}")
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai
```

### 2. Set Your API Key

Get an API key from [OpenAI Platform](https://platform.openai.com/api-keys), then:

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Bot

```bash
python code.py
```

### 4. Try It Out

```
You: What is an AI agent?
🤖: An AI agent is a system that can perceive its environment...
```

---

## 🎯 Exercises

### Exercise 1: Temperature Experiment (Easy)
**Goal:** Understand how temperature affects output.

Modify the code to ask the same question with temperature values of 0.0, 0.5, and 1.0. Compare the outputs for creative vs. factual questions.

```python
questions = [
    "What is 2+2?",
    "Write a short poem about a robot."
]
temperatures = [0.0, 0.5, 1.0]

for q in questions:
    for t in temperatures:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": q}],
            temperature=t
        )
        print(f"Q: {q} | T={t} | A: {response.choices[0].message.content[:100]}")
```

### Exercise 2: Build a Simple CLI Chatbot (Medium)
**Goal:** Add conversation memory to the bot.

Modify `code.py` to maintain a `messages` list across multiple turns. The bot should remember earlier parts of the conversation.

**Hint:** Append each user message and assistant response to the `messages` list before the next API call.

### Exercise 3: Word Count Tracker (Medium)
**Goal:** Track how many tokens your conversations use.

Add a running total of tokens used across the session and print it when the user quits.

```python
total_tokens = 0
while True:
    # ... after each response ...
    total_tokens += response.usage.total_tokens
    print(f"Session total tokens: {total_tokens}")
```

### Exercise 4: System Prompt Engineer (Hard)
**Goal:** Build a bot with a specific personality.

Create three different bots using different system prompts:
1. A "Pirate" bot that speaks like a pirate
2. A "Shakespeare" bot that uses old English
3. A "Code Reviewer" bot that critiques Python code

```python
prompts = [
    "You are a pirate. Speak like a pirate in all responses.",
    "You are Shakespeare. Use archaic English and poetic expressions.",
    "You are a strict code reviewer. Critique Python code for bugs, style, and efficiency."
]
```

### Exercise 5: Multi-Turn Debate Bot (Hard)
**Goal:** Build a bot that can argue both sides of an issue.

Create a bot that can debate a topic from two opposing viewpoints, then synthesize the best arguments from each side.

```python
def debate(topic):
    # First, get arguments for side A
    # Then, get arguments for side B  
    # Finally, synthesize both into a balanced conclusion
    pass
```

---

## 🔧 Troubleshooting Guide

### Problem: "AuthenticationError: Incorrect API key"

**Cause:** The API key is missing, incorrect, or expired.

**Fixes:**
1. Verify your key is correct at https://platform.openai.com/api-keys
2. Check that `OPENAI_API_KEY` environment variable is set: `echo $OPENAI_API_KEY`
3. If using a `.env` file, ensure `load_dotenv()` is called before accessing the variable
4. Make sure you haven't hit the free tier limit or billing issues

### Problem: "RateLimitError: That model is currently overloaded"

**Cause:** Too many requests hitting the API simultaneously.

**Fixes:**
1. Wait a few seconds and retry (exponential backoff is best)
2. Reduce request frequency in your application
3. Consider using a different model that's less loaded (e.g., gpt-3.5-turbo vs gpt-4)
4. Check OpenAI's status page at https://status.openai.com

### Problem: "The response is cut off / incomplete"

**Cause:** The response hit the `max_tokens` limit before completing.

**Fixes:**
1. Increase `max_tokens` in your API call
2. Use a model with a larger context window if the prompt is long
3. If the model frequently cuts off mid-sentence, add instructions like "Finish your thought."

### Problem: "InvalidRequestError: Maximum context length exceeded"

**Cause:** Your conversation history + prompt exceeds the model's context window.

**Fixes:**
1. Trim older messages from your conversation history
2. Switch to a model with a larger context window (e.g., gpt-4-1106-preview with 128K context)
3. Summarize older portions of the conversation instead of including them verbatim

### Problem: "The bot gives the same answer every time"

**Cause:** Temperature is set to 0 (deterministic mode).

**Fixes:**
1. Increase temperature to 0.3–0.7 for creative variety
2. For factual questions, deterministic is correct behavior — verify your question is specific enough

### Problem: "Module 'openai' has no attribute 'OpenAI'"

**Cause:** You have an older version of the OpenAI library.

**Fixes:**
```bash
pip install --upgrade openai
# Verify version
python -c "import openai; print(openai.__version__)"
```

---

## 💡 Extension Ideas

### 1. Add Streaming Responses
Instead of waiting for the full response, stream tokens as they arrive:

```python
stream = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=messages,
    stream=True
)

for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

### 2. Build a Text Classifier
Use the Q&A bot architecture to classify text into categories:

```python
def classify(text, categories):
    prompt = f"Classify this text into one of these categories: {', '.join(categories)}\n\nText: {text}"
    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
```

### 3. Add Sentiment Analysis
Extend the bot to detect the emotional tone of user messages:

```python
def analyze_sentiment(text):
    response = client.chat.completions.create(
        messages=[{
            "role": "user",
            "content": f"Analyze the sentiment of this text: '{text}'. Reply with only: Positive, Negative, or Neutral."
        }]
    )
    return response.choices[0].message.content
```

### 4. Implement a Translation Bot
Use the same architecture with an appropriate system prompt:

```python
def translate(text, target_lang="English"):
    response = client.chat.completions.create(
        messages=[{
            "role": "system",
            "content": f"You are a professional translator. Translate the following text to {target_lang}. Only output the translation."
        }, {
            "role": "user",
            "content": text
        }]
    )
    return response.choices[0].message.content
```

### 5. Create a Todo List Assistant
Build a CLI-based task manager powered by the LLM:

```python
def todo_assistant(command):
    # Parse natural language commands like "add 'buy groceries' to my list"
    # Or "show my tasks for today"
    pass
```

---

## 🌍 Real-World Use Cases

### 1. Customer Support Chatbots
Companies like Intercom and Zendesk use LLM-powered bots to:
- Answer FAQs without human intervention
- Route complex issues to human agents
- Provide 24/7 first-line support

**Architecture pattern:** Q&A bot + conversation history + knowledge base retrieval.

### 2. Code Review Assistants
Tools like GitHub Copilot and Cursor use similar patterns to:
- Explain code changes to developers
- Answer questions about codebase
- Suggest improvements and bug fixes

### 3. Educational Tutors
Platforms like Khan Academy (Khanmigo) use LLM tutors to:
- Explain concepts in multiple ways until understanding
- Quiz students on learned material
- Provide personalized feedback

### 4. Content Drafting Tools
Marketing teams use LLM APIs to:
- Generate first drafts of blog posts or emails
- Repurpose content for different platforms
- Brainstorm headlines and taglines

### 5. Internal Knowledge Base Q&A
Enterprises use private LLM deployments to:
- Query internal documentation with natural language
- Search through policy manuals, handbooks, and SOPs
- Reduce time spent searching for information

---

## 📚 Further Reading

- [OpenAI API Documentation](https://platform.openai.com/docs/api-reference/introduction) — Official API reference
- [Chat Completions Guide](https://platform.openai.com/docs/guides/gpt/chat-completions-api) — Deep dive into the chat API
- [Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering) — How to write effective prompts
- [API Pricing](https://openai.com/pricing) — Current pricing for all models
- [Tokens calculator](https://platform.openai.com/tokenizer) — See how many tokens your text uses
- [OpenAI Cookbook](https://github.com/openai/openai-cookbook) — Example code and patterns

---

## 🚢 Next Steps

Once you understand this basic pattern, you're ready to add:

1. **Conversation history** — Remember previous messages *(Ch02)*
2. **Multiple turns** — Build actual conversations *(Ch02)*
3. **Tools** — Give the bot abilities like web search *(Ch02)*
4. **Code execution** — Run Python code the AI generates *(Ch04)*
5. **Memory** — Store and retrieve conversation context *(Ch07)*

---

**[← Back to Main README](../README.md) | [Chapter 2: Tool-Using Agent →](../02-tool-agent/)**
