# Chapter 2: Tool-Using Agent

> **Difficulty:** ⭐⭐ Intermediate  
> **Status:** ✅ Ready  
> **Estimated Time:** 30 minutes  

## 🎯 Overview

In this chapter, you'll build a **Tool-Using Agent** — an AI system that can call external functions to extend its capabilities beyond text generation. While a basic Q&A bot is limited to the knowledge in its training data, a tool-using agent can interact with the real world: perform calculations, search the web, check the weather, execute code, and more.

This is the architecture that powers the most capable AI systems today, including ChatGPT's plugins, Claude's tool use, and Agents like LangChain and AutoGPT.

## 🧠 What You'll Learn

- How to define tools using JSON schemas
- How the LLM decides when to call a tool
- Building a tool executor that runs functions and returns results
- Orchestrating the think → tool → respond cycle
- Best practices for tool description and error handling

---

## 📚 Theory Section: How Tool-Using Works

### The Fundamental Limitation of LLMs

Large Language Models are trained to predict text — they have no inherent ability to:
- Perform real-time calculations (they can be wrong on math)
- Access current information (they have a knowledge cutoff)
- Manipulate files, databases, or external systems
- Take actions in the real world

**Tool-using bridges this gap.** Instead of relying solely on the LLM's internal knowledge, we give the LLM access to external "tools" — functions it can call with specific arguments. The LLM decides *when* to call which tool, then incorporates the tool's output into its final response.

### The Tool-Using Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     Tool-Using Agent Architecture                │
│                                                                  │
│   User Query: "What's 15% of 2847?"                             │
│                         ↓                                        │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ Step 1: LLM Receives Query + Tool Definitions           │   │
│   │                                                          │   │
│   │ Tool definitions describe WHAT each tool does           │   │
│   │ (calculator, search, date, etc.)                        │   │
│   │ The LLM reads these and decides:                         │   │
│   │ "I should use the calculator tool"                       │   │
│   └──────────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ Step 2: LLM Returns a "Tool Call"                        │   │
│   │                                                          │   │
│   │ Instead of a text response, the LLM outputs:             │   │
│   │ {                                                         │   │
│   │   "name": "calculator",                                  │   │
│   │   "arguments": {"expression": "2847 * 0.15"}            │   │
│   │ }                                                         │   │
│   └──────────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ Step 3: Agent Executes the Tool                          │   │
│   │                                                          │   │
│   │ Agent calls: calculator("2847 * 0.15") → 427.05         │   │
│   └──────────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ Step 4: LLM Receives Tool Result                         │   │
│   │                                                          │   │
│   │ The agent sends back:                                    │   │
│   │ "Tool 'calculator' returned: 427.05"                    │   │
│   │ The LLM now has the answer and can respond.              │   │
│   └──────────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│              Final Response: "15% of 2847 is 427.05"            │
└─────────────────────────────────────────────────────────────────┘
```

### Tool Definition Format (JSON Schema)

Tools are defined using JSON Schema — a standardized format that describes:
1. The tool's **name** — how the LLM refers to it
2. The tool's **description** — when and why to use it
3. The **parameters** — what inputs the tool needs

```json
{
    "name": "calculator",
    "description": "Evaluate a mathematical expression. Use this when you need to perform calculations like addition, subtraction, multiplication, division, exponents, square roots, etc. Input should be a valid Python expression as a string.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "A mathematical expression in Python syntax, e.g., '2+2', 'sqrt(144)', '2847 * 0.15'"
            }
        },
        "required": ["expression"]
    }
}
```

**Key insight:** The `description` field is critical! The LLM uses it to decide *whether* to call the tool. Be specific about:
- What the tool does
- When to use it (vs. other tools)
- What the expected input/output looks like

### Function Calling vs. Natural Language

OpenAI introduced **Function Calling** (now just called "tools") in June 2023. Before this, developers had to use complex prompting tricks ("If you need to search, say 'SEARCH: ...'") that were fragile and unreliable.

With native function calling:
- The LLM outputs a structured JSON object (not natural language)
- The format is enforced by the API, not prompt engineering
- It's more reliable and predictable
- The API returns both the function call AND text in the same response

### Multi-Tool Orchestration

More sophisticated agents can call multiple tools in sequence or parallel:

```
User: "What's the weather in Tokyo AND what's 15% of 2847?"

┌────────────────────────────────────────────────────────────┐
│ LLM decides: TWO tools needed                               │
│                                                              │
│ Tool Call 1: calculator → 427.05                           │
│ Tool Call 2: weather(city="Tokyo") → "Sunny, 23°C"         │
│                                                              │
│ LLM synthesizes both results:                               │
│ "Tokyo is sunny at 23°C, and 15% of 2847 equals 427.05"    │
└────────────────────────────────────────────────────────────┘
```

### Why Tool Descriptions Matter

**Poor description (vague):**
```json
{
    "name": "search",
    "description": "Search the web"
}
```
→ The LLM might call this for almost any question, or never call it.

**Good description (specific):**
```json
{
    "name": "web_search",
    "description": "Search the web for current information, news, facts, or opinions. Use this when you need up-to-date information that might not be in your training data, or when asked about recent events. For historical facts, your training data is sufficient — use this tool only for recent or real-time information."
}
```
→ The LLM knows exactly when to use it and when not to.

### Tool Error Handling

Tools can fail. A calculator might get a malformed expression, a search might return no results, a file might not exist. Your agent must handle these gracefully:

```python
def execute_tool(tool_name, arguments):
    try:
        if tool_name == "calculator":
            result = eval(arguments["expression"])  # ⚠️ In real code, use safer eval!
            return {"success": True, "result": result}
        # ... other tools ...
    except SyntaxError:
        return {"success": False, "error": "Invalid mathematical expression"}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

---

## 📖 The Code Explained (Line-by-Line)

### 1. Tool Definitions

```python
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a mathematical expression. Use this when you need precise calculations (arithmetic, exponents, roots, etc.). Input should be a valid Python expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A mathematical expression in Python syntax, e.g., '2+2', 'sqrt(144)', '2847 * 0.15'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    # ... more tools
]
```

**What's happening:**
- `TOOLS` is a list of tool definitions following OpenAI's format
- Each tool has a `type` (always "function") and a `function` object
- The `function` object contains the JSON Schema for the tool
- This list is passed to the API so the model knows what tools are available

### 2. Tool Executor

```python
AVAILABLE_TOOLS = {
    "calculator": calculate,
    "search": search_web,
    "date": get_current_date,
    "word_count": count_words,
}

def execute_tool(tool_name, tool_args):
    """Execute a tool and return its result."""
    if tool_name not in AVAILABLE_TOOLS:
        return {"error": f"Unknown tool: {tool_name}"}
    
    try:
        result = AVAILABLE_TOOLS[tool_name](**tool_args)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**Key insight:** The executor maps tool names (strings) to actual Python functions. This keeps your tool implementations isolated from the LLM interaction logic.

### 3. The Agent Loop

```python
def run_agent(user_message):
    messages = [
        {"role": "system", "content": "You have access to tools. Use them when needed."},
        {"role": "user", "content": user_message}
    ]
    
    while True:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            tools=TOOLS,  # ← Pass tool definitions to the model
            tool_choice="auto"  # ← Model decides when to use tools
        )
        
        # Check if the model wants to call a tool
        if response.choices[0].finish_reason == "tool_calls":
            tool_calls = response.choices[0].message.tool_calls
            
            # Execute each tool call
            for tool_call in tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                
                tool_result = execute_tool(tool_name, tool_args)
                
                # Add the tool result back to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": json.dumps(tool_result)
                })
            
            # Loop continues — model sees tool results and can respond
            continue
        
        # If not a tool call, return the model's text response
        return response.choices[0].message.content
```

**Step-by-step:**
1. Build the messages list with system prompt and user message
2. Call the API with `tools=TOOLS` — this tells the model about available tools
3. Check `finish_reason == "tool_calls"` — if true, the model wants to use a tool
4. Extract the tool name and arguments from the response
5. Execute the tool using our executor function
6. Append the tool result back to messages as a `tool` role message
7. Loop back — the model sees the tool result and can now respond (or call another tool)
8. If `finish_reason` is anything else (e.g., "stop"), return the text response

### 4. Calculator Tool Implementation

```python
import ast
import operator

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Sqrt: lambda x: x ** 0.5,  # Custom handler for sqrt
}

class SafeEval:
    """Safely evaluate simple mathematical expressions."""
    
    ALLOWED_NAMES = {
        'abs': abs,
        'round': round,
        'min': min,
        'max': max,
        'sum': sum,
        'sqrt': lambda x: x ** 0.5,
        'pow': pow,
    }
    
    def __init__(self, expression):
        self.expression = expression
    
    def eval(self):
        # Parse the expression into an AST
        node = ast.parse(self.expression, mode='eval')
        
        # Evaluate safely, only allowing math operations
        return self._eval_node(node.body)
    
    def _eval_node(self, node):
        if isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return OPERATORS[type(node.op)](left, right)
        elif isinstance(node, ast.Call) and node.func.id in self.ALLOWED_NAMES:
            args = [self._eval_node(arg) for arg in node.args]
            return self.ALLOWED_NAMES[node.func.id](*args)
        # ... more handlers
```

**Why use AST parsing instead of `eval()`?**
- `eval("__import__('os').system('rm -rf /')")` would delete your files!
- AST parsing only allows specific operations — it's a sandbox
- We only allow math operations and a whitelist of function names

---

## 🔧 Tools in This Chapter

| Tool | Purpose | Example Input | Output |
|------|---------|---------------|--------|
| **Calculator** | Math operations | `"2847 * 0.15"` | `427.05` |
| **Search** | Web search | `"AI news today"` | List of results |
| **Date** | Current date/time | `()` (no args) | `"2024-01-15 14:32:00"` |
| **Word Count** | Text analysis | `"Hello world"` | `{"words": 2, "chars": 10}` |

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai requests
```

### 2. Set Your API Key

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Agent

```bash
python code.py
```

### 4. Try It Out

```
You: What's 15% of 2847?
🤖: I'll use the calculator tool...
🧮 Calculator: 427.05
🤖: 15% of 2847 is 427.05

You: What's the weather in Tokyo?
🤖: I'll check the weather for you...
🌤️ Weather: Sunny, 23°C in Tokyo
🤖: It's sunny and 23°C in Tokyo today!
```

---

## 🎯 Exercises

### Exercise 1: Add a Unit Converter Tool (Easy)
**Goal:** Add a tool that converts between units.

```python
def convert_units(value, from_unit, to_unit):
    """Convert between units (e.g., km to miles, celsius to fahrenheit)."""
    conversions = {
        ("km", "miles"): lambda x: x * 0.621371,
        ("miles", "km"): lambda x: x * 1.60934,
        ("celsius", "fahrenheit"): lambda x: x * 9/5 + 32,
        ("fahrenheit", "celsius"): lambda x: (x - 32) * 5/9,
        # Add more...
    }
    key = (from_unit.lower(), to_unit.lower())
    if key not in conversions:
        return f"Conversion not supported: {from_unit} to {to_unit}"
    return round(conversions[key](value), 2)
```

### Exercise 2: Add a Currency Converter (Medium)
**Goal:** Use a real API to convert currencies.

```python
def convert_currency(amount, from_currency, to_currency):
    """Convert between currencies using exchange rates."""
    # Use a free API like exchangerate-api.com
    # Fetch current rates and calculate conversion
    pass
```

### Exercise 3: Build a Multi-Tool Query (Medium)
**Goal:** Ask a question that requires two different tools.

Example: "What's the square root of 144, plus 25?"

This requires the calculator tool for both operations.

### Exercise 4: Tool Selection Strategy (Hard)
**Goal:** Compare `tool_choice="auto"` vs `tool_choice="required"`.

- `"auto"`: The model decides whether to use a tool
- `"required"`: The model MUST use at least one tool

Test with questions like:
- "Hello, how are you?" (no tool needed — should still work with auto)
- "Calculate 2+2" (tool needed)

### Exercise 5: Build a Tool That Reads Files (Hard)
**Goal:** Add a file reading tool with security constraints.

```python
def read_file(path, max_lines=100):
    """Read a file with security checks."""
    # 1. Check path doesn't contain ".." (directory traversal)
    # 2. Check file is within an allowed directory
    # 3. Limit to max_lines
    pass
```

---

## 🔧 Troubleshooting Guide

### Problem: "Tool call was not completed"

**Cause:** The model tried to call a tool but the response was truncated or malformed.

**Fixes:**
1. Increase `max_tokens` — the response might be getting cut off mid-tool-call
2. Simplify your tool schemas — fewer parameters = less chance of errors
3. Make tool descriptions clearer so the model calls tools correctly

### Problem: "Invalid argument" errors

**Cause:** The model is passing arguments that don't match your tool's expected parameters.

**Fixes:**
1. Double-check your JSON Schema matches your Python function signature
2. Add validation in your tool executor to provide helpful error messages
3. Review the raw tool call from the model to see what arguments it sent

### Problem: Model doesn't call the tool when it should

**Cause:** The tool description might be too vague or the description doesn't match what the user is asking.

**Fixes:**
1. Make tool descriptions more specific about when to use them
2. Add examples in the description (e.g., "Example: 'What is 15% of 100?' should use calculator")
3. Consider adding a `system` message that explicitly instructs the model to use tools for specific types of questions

### Problem: Tool executor can't find the function

**Cause:** Tool name mismatch between the definition and `AVAILABLE_TOOLS` dictionary.

**Fixes:**
```python
# Debug: print available tools
print(list(AVAILABLE_TOOLS.keys()))

# Check the tool definition name matches exactly
# Definition: "name": "calculator"
# Dictionary: AVAILABLE_TOOLS["calculator"] ✓
```

### Problem: "Unsupported operand types" or math errors

**Cause:** Calculator received input it can't handle (e.g., text instead of numbers).

**Fixes:**
1. Add input validation in the calculator
2. Return a friendly error: "I couldn't evaluate that expression. Please provide a valid math expression like '2+2' or 'sqrt(144)'"

### Problem: Search returns no useful results

**Cause:** Search API limitation or query formatting issue.

**Fixes:**
1. Try a different search API (DuckDuckGo, SerpAPI, etc.)
2. Check that your User-Agent header is set correctly
3. Verify the search query is URL-encoded properly

---

## 💡 Extension Ideas

### 1. Parallel Tool Execution
When the model calls multiple independent tools, execute them simultaneously:

```python
import concurrent.futures

def execute_tools_parallel(tool_calls):
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = {
            executor.submit(execute_tool, tc.function.name, json.loads(tc.function.arguments)): tc
            for tc in tool_calls
        }
        results = {}
        for future in concurrent.futures.as_completed(futures):
            tc = futures[future]
            results[tc.id] = future.result()
        return results
```

### 2. Tool Error Recovery
If one tool fails, try an alternative approach:

```python
def execute_with_fallback(tool_name, args):
    try:
        return AVAILABLE_TOOLS[tool_name](**args)
    except ToolError as e:
        if tool_name == "search":
            # Fallback to a different search source
            return backup_search(args["query"])
        raise
```

### 3. Tool Use Metadata
Track which tools are used most often:

```python
tool_usage_stats = defaultdict(int)

def execute_tool(tool_name, args):
    tool_usage_stats[tool_name] += 1
    # ... execute ...
```

### 4. Composable Tools
Build tools that can call other tools:

```python
def complex_calculator(expression):
    """Evaluate a complex expression, auto-using the calculator tool."""
    # Parse the expression, identify sub-operations
    # For each sub-operation, call the calculator tool
    # Combine results and return
    pass
```

### 5. Tool for Database Queries
Build a tool that safely queries a SQLite database:

```python
def query_database(sql):
    """Execute a SELECT query on the database."""
    # Only allow SELECT statements (no INSERT/UPDATE/DELETE)
    # Parse the SQL to validate it's a safe query
    pass
```

---

## 🌍 Real-World Use Cases

### 1. AI Assistants with Web Access
Apps like Perplexity.ai and Arc Search use search tools to provide real-time information:

```
User: "What are the top tech stocks today?"
Tool: web_search(query="top tech stocks 2024")
Result: [AAPL, MSFT, GOOGL, ...]
Response: "The top tech stocks today are AAPL at $182, MSFT at $378..."
```

### 2. Calendar and Scheduling Assistants
Tools like x.ai and Clockwise use calendar APIs to:
- Check your calendar availability
- Find meeting times
- Book meetings automatically
- Send calendar invites

```
User: "Schedule a 30-minute meeting with John next week"
Tool: calendar.check_availability(user="john", duration=30, window="next week")
Result: ["Monday 2pm", "Tuesday 10am", "Wednesday 3pm"]
Tool: calendar.book_meeting(...)
Result: "Meeting booked for Tuesday 10am"
```

### 3. Code Execution Environments
GitHub Copilot, Cursor, and Replit use code execution tools to:
- Run the code the AI generates
- Show the user the actual output
- Catch bugs before the user runs the code

### 4. Data Analysis Agents
Agents like BloombergGPT and FinPilot use tools to:
- Pull financial data from APIs
- Run calculations on the data
- Generate charts and visualizations
- Produce reports

### 5. Home Automation
AI assistants like Google Home and Alexa use tool-like integrations to:
- Control smart lights ("Turn on the living room lights")
- Adjust thermostats
- Lock/unlock doors
- Play music

---

## 📚 Further Reading

- [OpenAI Function Calling Docs](https://platform.openai.com/docs/guides/gpt/function-calling) — Official guide to tool-using
- [Tool Use with Claude](https://docs.anthropic.com/en/docs/build-with-claude/tool-use) — Anthropic's approach to tools
- [LangChain Tools](https://python.langchain.com/docs/modules/agents/tools) — Hundreds of pre-built tools
- [ReAct Prompting (arxiv.org)](https://arxiv.org/abs/2210.03629) — Reasoning + Acting framework
- [Microsoft AutoGen](https://microsoft.github.io/autogen/) — Multi-agent frameworks
- [CrewAI](https://docs.crewai.com/) — Multi-agent orchestration

---

## 📊 Architecture Comparison

### Simple Q&A Bot (Chapter 1)
```
User → LLM → Response
```
- No tools, no memory
- Single-shot question answering
- Limited to training knowledge

### Tool-Using Agent (Chapter 2)
```
User → LLM → Tool → LLM → Response
```
- LLM can call external functions
- Real-time calculations, web search
- More capable but still single-turn

### (Future) Memory-Augmented Agent
```
User → Memory → LLM → Tool → LLM → Response
```
- Adds conversation memory
- Can reference earlier context
- Personalized responses

### (Future) Autonomous Agent
```
User → Goal → Plan → Execute → Observe → Adapt → ...
```
- Multi-step planning
- Self-correcting
- Minimal human intervention

---

## 🚢 Next Steps

Now that your agent can use tools, consider adding:

1. **Conversation memory** — Remember context across turns (Ch07)
2. **Browser automation** — Browse websites and extract info (Ch03)
3. **Code execution** — Run Python code dynamically (Ch04)
4. **Research automation** — Search multiple sources and summarize (Ch05)
5. **Multi-modal input** — Process images, not just text (Ch06)

---

**[← Back to Main README](../README.md) | [Chapter 2: Tool-Using Agent →](../02-tool-agent/)**

**[← Previous Chapter](../01-qa-bot/README.md) | [Next Chapter →](../03-browser-agent/README.md)**
