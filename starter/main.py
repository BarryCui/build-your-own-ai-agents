"""
🚀 START HERE: The Simplest Possible AI Agent
==============================================

This is the smallest, simplest AI agent you can build.
50 lines. Everything in one file. No dependencies except openai.

THEORY: Why does this work?
---------------------------
Large Language Models (LLMs) like GPT are trained to predict the next
token given a sequence of tokens. When we send:
  - A "system" message (instructions)
  - A "user" message (the question)

The model predicts what comes next. That's all an LLM is — a next-token
predictor. But when trained on vast amounts of text, "next token prediction"
looks remarkably like "thinking" and "answering questions."

KEY INSIGHT: The "system" message is your secret weapon.
It sets the AI's behavior without the user ever seeing it.
You can make the AI adopt any persona, expertise, or constraints.

Run:
    pip install openai
    export OPENAI_API_KEY=sk-your-key-here
    python main.py
"""

# ===========================================
# THEORY: Imports are just bringing in tools
# ===========================================
# We need the OpenAI client to talk to their API.
# That's it. One import. One dependency.

from openai import OpenAI

# ===========================================
# THEORY: The client is your interface to the API
# ===========================================
# Think of it like a phone — you don't wire phones together directly,
# you use the phone as an interface. The client is your interface
# to OpenAI's models.

# IMPORTANT: Never hardcode API keys. Use environment variables.
# The pattern: os.environ.get("KEY", "default") → get from env or use default
import os
API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")

# Create the client instance
client = OpenAI(api_key=API_KEY)


# ===========================================
# THEORY: The "messages" array is the conversation
# ===========================================
# Each message has:
#   - role: Who is speaking?
#     • "system" = The AI's persona/instructions (hidden from user)
#     • "user" = Human input
#     • "assistant" = AI's previous responses (for multi-turn convos)
#   - content: What they said
#
# The model processes this ENTIRE array each time.
# It doesn't "remember" — it just sees all messages at once.
# This is why long conversations get expensive (and slow).

def ask(question: str) -> str:
    """
    THEORY: This is the core pattern.
    
    Send a question → Get an answer.
    No tools, no memory, no fancy stuff.
    
    REAL-WORLD USE CASE:
    - Customer service bots
    - FAQ answerers
    - Simple automation of "answer this question"
    
    LIMITATION:
    - No memory of previous questions in the same session
    - Can't take actions (no tools)
    - Hallucinates on topics it doesn't know
    
    Args:
        question: What the user wants to know
        
    Returns:
        The AI's response as a string
    """
    
    # LEARNING: Temperature controls randomness.
    #   0.0 = Same input → Same output (deterministic)
    #   0.7 = Some creativity, still mostly focused
    #   1.0 = Wild creativity, might be gibberish
    # For Q&A, you want 0.5-0.7. For creative writing, 0.8-1.0.
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Fast + cheap + good enough
        messages=[
            {
                "role": "system",
                "content": "You are a helpful, concise assistant. Answer questions directly without unnecessary preamble."
            },
            {
                "role": "user", 
                "content": question
            }
        ],
        max_tokens=300,  # ~225 words max. Controls cost + prevents runaway
        temperature=0.7   # Balance between precise and natural
    )
    
    # THEORY: Why .choices[0]?
    # The API can return MULTIPLE possible responses (beam search).
    # We only want the first (best) one for now.
    # In production, you might want to compare multiple choices.
    
    return response.choices[0].message.content


# ===========================================
# THEORY: The interactive loop
# ===========================================
# This pattern lets users have a conversation.
# Type "quit" → exit. Type question → get answer.
# 
# REAL-WORLD PATTERN: This is how CLI chatbots work.
# The same pattern, scaled up, is how ChatGPT CLI tools work.

def chat():
    """Interactive chat loop. Type a question, get an answer, repeat."""
    
    print("=" * 50)
    print("🤖 Simplest AI Agent - Type 'quit' to exit")
    print("=" * 50)
    print()
    
    if API_KEY == "YOUR_API_KEY_HERE":
        print("⚠️  Running in DEMO mode (no API key set)")
        print("   Set: export OPENAI_API_KEY=sk-...")
        print()
    
    while True:
        question = input("You: ").strip()
        
        if question.lower() in ["quit", "exit", "q"]:
            print("\n👋 Goodbye!")
            break
        
        if not question:
            continue
            
        try:
            answer = ask(question)
            print(f"\n🤖: {answer}\n")
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


# ===========================================
# THEORY: This is the entry point
# ===========================================
# if __name__ == "__main__": means:
# "Only run this when the file is executed directly, not when imported"
# Standard Python pattern for reusable modules + scripts.

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # CLI mode: python main.py "What is AI?"
        question = " ".join(sys.argv[1:])
        print(f"❯ {question}\n")
        print(f"🤖: {ask(question)}")
    else:
        # Interactive mode
        chat()


# ===========================================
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
# ===========================================
