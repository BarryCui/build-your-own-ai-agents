"""
Chapter 2: Tool-Using Agent
============================

THE BREAKTHROUGH: Giving AI the ability to TAKE ACTIONS.

In Chapter 1, the AI could only GENERATE TEXT. Now it can
CALL FUNCTIONS and use the results. This is the difference
between a chatbot and an agent.

WHAT THIS CHAPTER TEACHES:
- What "tool calling" actually means (it's not magic)
- How to define tool schemas for LLMs
- The ReAct pattern (Reason + Act)
- How to execute tools safely and feed results back

THEORY: Why Tool Calling Works
-------------------------------
Here's the secret: tool calling is just structured output parsing.

1. You tell the LLM what functions exist (via a schema)
2. The LLM decides IF it needs a tool based on the question
3. The LLM outputs a structured JSON object naming the function
4. Your code EXECUTES the function (not the LLM!)
5. You feed the RESULT back to the LLM
6. The LLM generates a natural language response

THE LLM DOESN'T EXECUTE CODE. Your Python executes.
The LLM just decides WHEN and WHICH function to call.

KEY INSIGHT: This is why tool calling is powerful but not dangerous.
The AI recommends actions; YOUR CODE decides whether to execute them.
You can add safety checks, permissions, logging, whatever you want.

THEORY: The ReAct Pattern
--------------------------
ReAct = Reasoning + Acting

The classic loop for tool-using agents:

1. THINK: Analyze the question. Do I need a tool?
2. DECIDE: Choose which tool (if any) to call
3. ACT: Execute the tool, get results
4. OBSERVE: Feed results back to the LLM
5. REPEAT until the question is answered

This is EXACTLY how you think. "Should I use a calculator?
Let me calculate. Okay, now should I search? Let me search."
ReAct is formalizing that human reasoning process.

WHAT YOU'LL BUILD:
- An AI agent with three tools:
  - Calculator (math expressions)
  - Date/Time (current date)
  - Text Analyzer (word/character counts)
- A ReAct loop that decides when to call tools
- Demo mode that works without API keys

REAL-WORLD USE CASES:
- Assistants that book flights (tool: API call to airline)
- Research bots (tool: web search)
- Coding assistants (tool: execute code)
- Any agent that needs external data/actions

THEORY: Tool Schema Design
--------------------------
The tool schema tells the LLM:
1. WHAT functions exist (name, description)
2. WHEN to use them (description explains use cases)
3. WHAT arguments it needs (parameters with types + descriptions)

Good tool schema design is an ART. Key principles:
- Descriptions should explain WHEN to use the tool
- Parameter descriptions should be clear about expected format
- Required vs optional parameters must be explicit

Run:
    pip install openai
    export OPENAI_API_KEY=sk-your-key-here
    python code.py

Requirements:
    pip install openai

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key
"""

import os
import json
import re
from datetime import datetime
from openai import OpenAI

# ============================================
# Configuration
# ============================================

API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")
client = OpenAI(api_key=API_KEY)

# ============================================
# THEORY: Tool Schemas
# ============================================
# This is the MOST IMPORTANT part of tool calling.
# The schema is your interface contract with the LLM.
#
# A good schema has:
# 1. Name: What the function is called
# 2. Description: WHEN and WHY to use it (be specific!)
# 3. Parameters: What inputs it needs, with types and examples
#
# The description is crucial. The LLM uses it to decide
# WHEN to call the tool. Make it clear and concrete.

TOOLS = [
    {
        # THEORY: Calculator tool
        # Why "calculate" and not "calculator"?
        # - Tool names are camelCase by convention
        # - Short, descriptive, matches function name
        #
        # THEORY: The description tells the LLM WHEN to use this
        # We specifically mention math operations, percentages, etc.
        # because we want the LLM to delegate MATH to this tool
        # rather than trying to calculate itself (LLMs are BAD at math!)
        
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression and return the result. "
                          "Use this for any math operations like addition, subtraction, "
                          "multiplication, division, square roots, percentages, etc. "
                          "IMPORTANT: Use this instead of trying to calculate mentally — "
                          "the AI is much better at reasoning about math than computing it.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A mathematical expression like '2 + 2', 'sqrt(144)', "
                                      "'15% of 2847', '(45 + 55) * 2'. Use standard math notation."
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        # THEORY: Date/Time tool
        # This is a tool that requires NO parameters
        # Why? Because the LLM just needs to ASK for the time
        # and we'll return it. No inputs needed.
        #
        # THEORY: Tools without parameters still need a
        # "parameters": {"type": "object", "properties": {}}
        # The empty "properties" means no parameters.

        "type": "function",
        "function": {
            "name": "get_date",
            "description": "Get the current date and time. Use this when the user asks "
                          "about the current date, time, day of week, or needs to know "
                          "when something is happening. Essential for scheduling, "
                          "date-related questions, and knowing 'today'.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        # THEORY: Text analysis tool
        # This shows multiple parameters and enum options.
        # The enum restricts what strings the LLM can use,
        # which reduces errors and makes parsing easier.

        "type": "function",
        "function": {
            "name": "analyze_text",
            "description": "Analyze text to count words, characters, or sentences. "
                          "Use this when the user asks about text length, word count, "
                          "or needs text statistics. Great for writing assistance, "
                          "SEO analysis, or any task involving text metrics.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to analyze"
                    },
                    "analysis_type": {
                        "type": "string",
                        "enum": ["words", "characters", "sentences", "full"],
                        "description": "What to analyze: 'words' (count words), "
                                      "'characters' (count chars), 'sentences' (count sentences), "
                                      "'full' (all of the above)"
                    }
                },
                "required": ["text", "analysis_type"]
            }
        }
    }
]

# ============================================
# THEORY: Tool Implementations
# ============================================
# These are the ACTUAL Python functions that run
# when the LLM calls a tool. They live in YOUR code,
# not in the LLM.
#
# SECURITY NOTE: These are safe implementations.
# The calculator uses eval() with a restricted character set.
# In production, you'd want even more restrictions, or use
# something like ast.literal_eval() or a math parser library.
#
# IMPORTANT: Tools should NEVER make external API calls
# (except intentionally). They should be quick and deterministic.

def calculate(expression: str) -> str:
    """
    Safely evaluate a mathematical expression.
    
    THEORY: Why not just use eval() directly?
    Because eval() can run ANY Python code, not just math.
    Someone could pass "os.system('rm -rf /')" and destroy everything.
    
    Our implementation:
    1. Checks that ONLY math characters are present
    2. Replaces "^" with "**" for exponentiation
    3. Replaces "sqrt" with "math.sqrt" 
    4. Only then evaluates safely using eval with restricted globals
    
    This is still not 100% secure but good enough for a demo.
    Production would use a proper expression parser.
    
    Args:
        expression: A math expression like "2 + 2" or "sqrt(144)"
    
    Returns:
        The result as a string
    """
    try:
        # THEORY: Whitelist approach to security
        # Only allow known-safe characters for math
        allowed_chars = set("0123456789+-*/.() sqrt,\t ")
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in expression"
        
        # THEORY: Convert human notation to Python notation
        expression = expression.lower()
        expression = expression.replace("^", "**")           # 2^3 → 2**3
        expression = expression.replace("sqrt", "math.sqrt") # sqrt(16) → math.sqrt(16)
        
        # THEORY: Restricted eval
        # {"__builtins__": {}} removes all built-in functions
        # {"math": math} gives access only to the math module
        # This limits what can be executed
        import math
        result = eval(expression, {"__builtins__": {}, "math": math}, {})
        
        # THEORY: Format floats nicely
        # Remove trailing zeros: 10.0 → 10, 3.14159 → 3.14159
        if isinstance(result, float):
            result = round(result, 10)
            if result == int(result):
                result = int(result)
        
        return str(result)
    
    except ZeroDivisionError:
        return "Error: Division by zero"
    except Exception as e:
        return f"Error: {str(e)}"


def get_date() -> str:
    """
    Get the current date and time.
    
    THEORY: This tool doesn't need parameters because
    the concept of "current time" is universal and unambiguous.
    The LLM just needs to ASK for it.
    
    In contrast, a "weather" tool would need a "location" parameter
    because "weather" alone is ambiguous (which city?).
    
    Returns:
        Current date/time as a formatted string
    """
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S (%A)")


def analyze_text(text: str, analysis_type: str) -> str:
    """
    Analyze text and return statistics.
    
    THEORY: This tool does basic NLP without any ML models.
    Just string manipulation! Counting words, characters, sentences.
    
    Real-world NLP would use spaCy, NLTK, or transformers,
    but for basic stats, simple Python works fine.
    
    Args:
        text: The text to analyze
        analysis_type: 'words', 'characters', 'sentences', or 'full'
    
    Returns:
        Analysis results as a string
    """
    if analysis_type == "words":
        words = len(text.split())
        return f"Word count: {words}"
    
    elif analysis_type == "characters":
        return f"Character count: {len(text)}"
    
    elif analysis_type == "sentences":
        # THEORY: Sentence detection is trickier than it looks
        # Simple approach: count punctuation endings (.!?)
        # Real approach would use NLP to handle edge cases
        # like "Dr. Smith" or "i.e." or URLs
        sentences = len(re.findall(r'[.!?]+', text))
        return f"Sentence count: {max(1, sentences)}"
    
    elif analysis_type == "full":
        words = len(text.split())
        chars = len(text)
        sentences = len(re.findall(r'[.!?]+', text))
        return f"Words: {words}, Characters: {chars}, Sentences: {max(1, sentences)}"
    
    return "Unknown analysis type"


# Map tool names to their functions
# THEORY: This dictionary lets us look up the function
# by name (string) rather than calling it directly.
# The LLM gives us a string name; we need to convert it
# to an actual function call.
TOOL_FUNCTIONS = {
    "calculate": calculate,
    "get_date": get_date,
    "analyze_text": analyze_text
}


# ============================================
# THEORY: The Agent Loop (ReAct Pattern)
# ============================================

def run_tool_agent(user_message: str, show_reasoning: bool = True) -> str:
    """
    Run the tool-using agent with a user message.
    
    THEORY: The ReAct Loop Implementation
    
    1. Build conversation with system prompt explaining tools
    2. Call LLM with tools available
    3. LLM decides: no tool (respond) OR call tool (continue)
    4. If tool called:
       a. Execute the tool function
       b. Add result to conversation as a "tool" role message
       c. Call LLM again with updated context
    5. Repeat until LLM responds without tool calls
    
    This is the CORE PATTERN for ALL tool-using agents.
    Every framework (LangChain, AutoGPT, etc.) uses some
    variation of this loop.
    
    THEORY: Maximum iterations
    We cap at 5 iterations to prevent infinite loops.
    This can happen if:
    - The LLM keeps calling the same tool
    - The tool keeps returning errors
    - The question keeps requiring more sub-questions
    
    In production, you'd want smarter loop detection.
    
    Args:
        user_message: The user's question
        show_reasoning: Whether to show tool-calling reasoning
    
    Returns:
        The agent's final response
    """
    
    # Build conversation with system prompt
    # THEORY: The system prompt is crucial here.
    # We tell the LLM:
    # 1. What tools are available
    # 2. WHEN to use them (general guidance)
    # 3. That it should incorporate tool results naturally
    messages = [
        {
            "role": "system",
            "content": """You are a helpful assistant with access to tools.
            
Available tools:
- calculate: Evaluate math expressions (for any calculation needs)
- get_date: Get current date/time (for scheduling, "today" questions)
- analyze_text: Count words, characters, or sentences (for text statistics)

Guidelines:
- Use a tool if the question requires precise calculation or current information
- After getting a tool result, incorporate it naturally into your response
- Don't mention that you're using tools — just use the information

Example:
User: What's 15% of 2847?
You: (calls calculate with "2847 * 0.15")
Tool result: 427.05
You: 15% of 2847 is 427.05. Here's how: 2847 × 0.15 = 427.05"""
        },
        {
            "role": "user",
            "content": user_message
        }
    ]
    
    # Maximum tool call iterations (prevent infinite loops)
    max_iterations = 5
    
    for iteration in range(max_iterations):
        
        # THEORY: Calling with tools
        # We pass the TOOLS array to tell the LLM what's available.
        # tool_choice="auto" lets the LLM decide whether to use a tool.
        # Alternatives: "none" (never use tools), "required" (must use tool)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )
        
        # Get the assistant's message
        assistant_message = response.choices[0].message
        
        # Add assistant's message to conversation
        # THEORY: We add it as "assistant" role
        # Later, tool results will be added as "tool" role
        messages.append({
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": assistant_message.tool_calls
        })
        
        # THEORY: No tool calls = final response
        # If the LLM didn't request any tools, it means
        # it's giving us a direct text response. We're done!
        if not assistant_message.tool_calls:
            return assistant_message.content or "I don't have a response."
        
        # Process each tool call
        # THEORY: Usually there's just one, but the API supports multiple
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            # THEORY: Arguments come as a JSON string
            # We parse it to get the actual parameters
            tool_args = json.loads(tool_call.function.arguments)
            
            if show_reasoning:
                print(f"\n🔧 Using tool: {tool_name}")
                print(f"   Args: {tool_args}")
            
            # Execute the tool
            # THEORY: This is where WE (not the LLM) run the code
            if tool_name in TOOL_FUNCTIONS:
                tool_result = TOOL_FUNCTIONS[tool_name](**tool_args)
            else:
                tool_result = f"Error: Unknown tool '{tool_name}'"
            
            if show_reasoning:
                print(f"   Result: {tool_result}")
            
            # THEORY: Tool results are added as "tool" role messages
            # with a tool_call_id to link them to the original call
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })
    
    return "I tried too many times. Please try a simpler question."


# ============================================
# THEORY: Demo Mode
# ============================================
# Demo mode is important for:
# - Testing without API costs
# - CI/CD pipelines
# - Demos when user hasn't set up their key
#
# Key insight: Our TOOLS work even without the API!
# The calculator, date, and text analyzer are pure Python.
# We just parse the user message to detect which to use.

def run_demo_mode(user_message: str) -> str:
    """
    Demo mode with REAL tool execution — no API key needed!
    
    THEORY: This shows that tool calling is TWO THINGS:
    1. The LLM deciding WHEN to call a tool (requires API)
    2. The tool ITSELF executing (just Python!)
    
    In demo mode, we skip step 1 (hardcode the detection)
    but demonstrate that step 2 actually works.
    
    This is valuable because it shows:
    - The tools are real, not mocked
    - The results are genuine calculations
    """
    msg_lower = user_message.lower()
    
    # Detect if user is asking for math
    # THEORY: Pattern matching for common math phrases
    needs_math = bool(re.search(r'\d+\s*[\+\-\*\/\^]\s*\d+', msg_lower)) or 'sqrt' in msg_lower or bool(re.search(r'\d+\s*%', msg_lower)) or 'percent' in msg_lower
    needs_date = 'date' in msg_lower or 'today' in msg_lower or 'time' in msg_lower
    needs_analysis = 'word' in msg_lower and 'count' in msg_lower
    
    if needs_math:
        # Extract numbers and operation
        nums = re.findall(r'\d+', msg_lower)
        if len(nums) >= 2:
            # Detect operation from natural language
            if 'times' in msg_lower or 'multiplied' in msg_lower:
                expression = f"{nums[0]}*{nums[1]}"
            elif 'plus' in msg_lower or '+' in msg_lower:
                expression = f"{nums[0]}+{nums[1]}"
            elif 'minus' in msg_lower or '-' in msg_lower:
                expression = f"{nums[0]}-{nums[1]}"
            elif 'divided' in msg_lower or '/' in msg_lower:
                expression = f"{nums[0]}/{nums[1]}"
            elif '^' in msg_lower:
                expression = f"{nums[0]}**{nums[1]}"
            else:
                expr_match = re.search(r'(\d+\.?\d*\s*[\+\-\*\/\^]\s*\d+\.?\d*)', msg_lower)
                if expr_match:
                    expression = expr_match.group().strip().replace('^', '**')
                else:
                    expression = f"{nums[0]}*{nums[1]}"
            
            result = calculate(expression)
            return f"🧮 Calculator tool called!\nExpression: {expression}\nResult: {result}"
        return "🧮 Calculator tool - please specify an expression"
    
    if needs_date:
        result = get_date()
        return f"📅 Date tool called!\n{result}"
    
    if needs_analysis:
        sample_text = "This is a sample sentence for analysis. It has multiple words."
        result = analyze_text(sample_text, "full")
        return f"📊 Text analysis tool called!\n{result}"
    
    return ("🛠️ **Demo Mode** - Set OPENAI_API_KEY to use the full agent!\n\n"
            "I can help with calculations, dates, and text analysis. Try:\n"
            "- 'What is 2+2?'\n"
            "- 'What day is it today?'\n"
            "- 'Count words in this sentence'")


# ============================================
# Interactive Chat
# ============================================

def chat_loop():
    """Run an interactive chat loop in the terminal."""
    
    print("=" * 60)
    print("🔧 Tool-Using Agent - Chapter 2 Demo")
    print("=" * 60)
    print()
    print("I can use tools to answer your questions!")
    print("- Calculate math expressions")
    print("- Get the current date/time")
    print("- Analyze text")
    print()
    print("Type 'quit' to exit.")
    print("-" * 60)
    
    use_api = API_KEY != "YOUR_API_KEY_HERE"
    
    if not use_api:
        print("⚠️  Note: Running in DEMO mode (no API key)")
        print("    Set OPENAI_API_KEY for real tool-calling.")
        print()
    
    while True:
        print()
        question = input("You: ")
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        if not question.strip():
            continue
        
        print()
        
        if use_api:
            try:
                response = run_tool_agent(question)
                print(f"🤖: {response}")
            except Exception as e:
                print(f"Error: {e}")
                print("Falling back to demo mode...")
                print(f"🤖: {run_demo_mode(question)}")
        else:
            print(f"🤖: {run_demo_mode(question)}")


def tool_agent(message: str) -> str:
    """
    Tool-Using Agent - routes messages to appropriate tools.
    
    This is the exported function for programmatic use.
    See chat_loop() for interactive mode.
    
    Args:
        message: User message that may require tool use
    
    Returns:
        Response after tool execution
    """
    use_api = API_KEY != "YOUR_API_KEY_HERE"
    
    if use_api:
        try:
            return run_tool_agent(message, show_reasoning=False)
        except Exception as e:
            return f"Error: {e}"
    else:
        return run_demo_mode(message)


# ============================================
# Run
# ============================================

if __name__ == "__main__":
    import sys
    
    if API_KEY == "YOUR_API_KEY_HERE":
        print("⚠️  OPENAI_API_KEY not set - running in demo mode")
        print()
    
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        result = tool_agent(message)
        print(result)
    else:
        chat_loop()


# ============================================
# 🎯 KEY TAKEAWAYS
# ===========================================
# 1. Tool calling = LLM decides WHAT to call + your code EXECUTES
# 2. The schema tells the LLM WHEN to use each tool
# 3. ReAct = Think → Decide → Act → Observe → Repeat
# 4. Demo mode lets tools work without API keys
# 5. Safety lives in YOUR code, not the LLM
#
# NEXT: Chapter 3 adds BROWSING (web scraping)
# Now the agent can gather information from the internet! 🌍
# ===========================================
