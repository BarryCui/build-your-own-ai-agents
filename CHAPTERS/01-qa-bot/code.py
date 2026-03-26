"""
Chapter 1: Simple Q&A Bot
==========================

THE FOUNDATION: How LLMs actually work under the hood.

Every AI agent is built on this pattern. Understanding it deeply
will make everything else in this course click.

WHAT THIS CHAPTER TEACHES:
- The "next token predictor" mental model (the truth about LLMs)
- How the system message controls behavior invisibly
- Why conversation history must be re-sent every turn
- The temperature/token tradeoff

THEORY: Why does this work?
---------------------------
Large Language Models are trained to predict the NEXT token given
ALL previous tokens. That's all. They're sophisticated pattern
matchers, not "intelligent" in the way humans are.

When you send:
  - System message (instructions)
  - User message (question)

The model predicts: "Given this context, what comes next?"

The result looks like "thinking" because the training data
included millions of examples of thoughtful responses.

KEY INSIGHT #1: The system message is invisible power.
It sets behavior without the user ever seeing it.
You can make the AI adopt ANY persona, expertise, or constraints.

KEY INSIGHT #2: There's no memory between API calls.
Each request sends the ENTIRE conversation. The model doesn't
"remember" — it just sees all messages at once. This is why
long conversations get expensive and slow.

WHAT YOU'LL BUILD:
- A simple Q&A bot that calls OpenAI's API
- Interactive chat loop
- Error handling for missing API keys

REAL-WORLD USE CASES:
- Customer service bots
- FAQ answerers
- Simple automation of question-answering
- Building blocks for more complex agents

LIMITATIONS (We'll fix these in later chapters):
- No memory of previous questions
- Can't take actions (no tools)
- Hallucinates on unfamiliar topics
- No guardrails or safety checks

Run:
    pip install openai
    export OPENAI_API_KEY=sk-your-key-here
    python code.py

Requirements:
    pip install openai

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key (get one at https://platform.openai.com/api-keys)
"""

import os
from openai import OpenAI

# ============================================
# THEORY: Configuration and API Keys
# ============================================
# IMPORTANT: Never hardcode API keys. Three patterns:
# 1. Environment variables (what we use here)
# 2. Config files (git-ignored, loaded at runtime)
# 3. Secret managers (AWS Secrets, HashiCorp Vault, etc.)
#
# Pattern 1 (env vars) is simplest for learning.
# Pattern 3 is required for production systems.
#
# WHY environment variables?
# - Keys aren't in source code (git, etc.)
# - Different environments (dev/staging/prod) can have different keys
# - Rotating keys doesn't require code changes

API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")

# ============================================
# THEORY: The OpenAI Client
# ============================================
# Think of the client as a "phone" to OpenAI's servers.
# You don't wire phones together directly — you use the phone interface.
# The client is your programmatic interface to their models.
#
# The client handles:
# - Authentication (your API key)
# - Request formatting
# - Response parsing
# - Rate limiting
# - Retries on failure

client = OpenAI(api_key=API_KEY)


# ============================================
# THEORY: The ask_question function
# ============================================
# This is the CORE PATTERN for LLM interaction.
# Every agent we build will use some variation of this.

def ask_question(question: str) -> str:
    """
    Send a question to GPT and return the response.
    
    THEORY: What's actually happening here?
    
    1. We create a "messages" array with roles:
       - "system": Instructions hidden from user
       - "user": The human's question
    
    2. We send this to the Chat Completions API
    
    3. The model predicts the next tokens given our input
    
    4. We extract the response from the "choices" array
    
    THEORY: Why .choices[0]?
    The API can return MULTIPLE possible responses (beam search).
    For most use cases, we want the first (best) one.
    In production, you might compare multiple choices for
    higher-stakes applications.
    
    THEORY: Why max_tokens?
    - Controls cost (you pay per token)
    - Prevents runaway responses
    - 100 tokens ≈ 75 words in English
    
    THEORY: Why temperature?
    - 0.0 = Deterministic (same input → same output)
      Use when: factual Q&A, code generation, translations
    - 0.5-0.7 = Balanced (what we use)
      Use when: general conversation, creative writing
    - 0.8-1.0 = Very creative/random
      Use when: brainstorming, creative fiction
    
    Args:
        question: The user's question as a string
    
    Returns:
        The assistant's response as a string
    """
    
    # LEARNING: temperature=0.7 is a safe default for general use.
    # Going lower (0.3) makes it more focused but robotic.
    # Going higher (0.9) makes it creative but unpredictable.
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Fast + cheap + good enough for most tasks
        messages=[
            {
                "role": "system",
                "content": """You are a helpful AI assistant. You provide clear, 
                concise, and accurate answers to user questions. When you don't 
                know something, you say so honestly. Avoid unnecessary preamble — 
                just answer the question directly."""
            },
            {
                "role": "user",
                "content": question
            }
        ],
        max_tokens=500,   # ~375 words max. Controls cost + prevents novels
        temperature=0.7   # Balance between precise and creative
    )
    
    # THEORY: Response object structure
    # response.choices        → Array of generated responses
    # response.choices[0]      → First (best) response
    # response.choices[0].message → The message object
    # response.choices[0].message.content → The actual text
    
    assistant_message = response.choices[0].message.content
    
    return assistant_message


# ============================================
# THEORY: The chat loop
# ============================================
# This pattern creates an interactive conversation.
# The loop runs until the user types "quit".
#
# REAL-WORLD PATTERN: This is how ALL CLI chatbots work.
# The same pattern, scaled up, powers ChatGPT CLI tools.
#
# THEORY: What's missing here?
# - No conversation history (we only send one question at a time)
# - No error recovery (what if API is down?)
# - No input validation
#
# We'll add all of these in later chapters.

def chat_loop():
    """
    Run an interactive chat loop in the terminal.
    
    THEORY: Why a loop?
    Each user input → API call → response → repeat.
    The "intelligence" is just repeated next-token prediction.
    """
    print("=" * 50)
    print("🤖 QA Bot - Chapter 1 Demo")
    print("=" * 50)
    print()
    print("I'm a simple Q&A bot powered by OpenAI!")
    print("Type 'quit' to exit.")
    print()
    
    while True:
        # Get user input
        question = input("You: ")
        
        # Check for exit command
        if question.lower() in ['quit', 'exit', 'q']:
            print()
            print("Goodbye! 👋")
            break
        
        # Skip empty questions
        if not question.strip():
            continue
        
        # Get AI response
        print()
        print("🤖: ", end="", flush=True)
        try:
            response = ask_question(question)
            print(response)
        except Exception as e:
            # LEARNING: Always handle API errors gracefully
            # In production, you'd want:
            # - Retry logic with exponential backoff
            # - User-friendly error messages
            # - Logging for debugging
            print(f"Error: {e}")
            print("Make sure your OPENAI_API_KEY is set correctly!")
        
        print()


# ============================================
# THEORY: The simple_chat function
# ============================================
# This is the "exported" function for use in other modules.
# The chat_loop is for interactive use; this is for programmatic use.
#
# WHY separate these?
# - chat_loop() is for CLI usage (human in the loop)
# - simple_chat() is for when OTHER code calls this agent
#
# Pattern: Export a simple interface, hide implementation details.

def simple_chat(message: str) -> str:
    """
    Simple Q&A bot - takes a message and returns an LLM response.
    
    THEORY: No tools, no memory — pure LLM text generation.
    This is the simplest possible "agent" — just input → output.
    
    In later chapters, we'll add:
    - Tools (Chapter 2): Give it abilities
    - Memory (Chapter 7): Remember conversations
    - Reasoning (Chapter 10): Think before responding
    
    REAL-WORLD USE CASE:
    This pattern scales to customer service bots, FAQ systems,
    and any Q&A automation where the questions are mostly
    independent of each other.
    
    Args:
        message: User's question
    
    Returns:
        LLM response as string
    """
    if API_KEY == "YOUR_API_KEY_HERE":
        # LEARNING: Demo mode is important for:
        # - Testing without API costs
        # - CI/CD pipelines (don't want API calls in tests)
        # - Demos when user hasn't set up their key
        return f"[Demo Mode] You asked: {message}. I would answer using OpenAI GPT, but no API key is set. Run: export OPENAI_API_KEY=sk-your-key-here"
    
    try:
        return ask_question(message)
    except Exception as e:
        return f"Error: {e}"


# ============================================
# THEORY: Entry point pattern
# ============================================
# if __name__ == "__main__" means:
# "Only run this when file is EXECUTED DIRECTLY, not when IMPORTED"
#
# WHY does this matter?
# - Allows file to be imported as a module (import chapter1_qa_bot)
# - Allows file to be run standalone (python code.py)
# - Standard Python pattern for reusable code + scripts

if __name__ == "__main__":
    import sys
    
    # Check if API key is set
    if API_KEY == "YOUR_API_KEY_HERE":
        print("⚠️  Warning: OPENAI_API_KEY not set!", flush=True)
        print("Running in demo mode...", flush=True)
    
    # CLI mode: python code.py "question here"
    # vs interactive: python code.py
    if len(sys.argv) > 1:
        # CLI mode - run the specified function with argument
        message = " ".join(sys.argv[1:])
        result = simple_chat(message)
        print(result)
    else:
        # Interactive mode
        chat_loop()


# ============================================
# 🎯 KEY TAKEAWAYS
# ===========================================
# 1. An LLM is a next-token predictor, not a "thinking" machine
# 2. The system message sets behavior without user seeing it
# 3. All messages are sent EVERY time (no built-in memory)
# 4. Temperature controls creativity vs. determinism
# 5. max_tokens controls cost and output length
#
# This is the foundation. Everything else in this course
# just adds more pieces on top of this basic pattern.
#
# NEXT: Chapter 2 adds TOOLS (calculators, search, etc.)
# This is where it gets interesting! 🔧
# ===========================================
