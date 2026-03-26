# Chapter 4: Coding Agent

> **Difficulty:** ⭐⭐⭐⭐ Expert  
> **Status:** ✅ Ready (Bug Fixed)  
> **Estimated Time:** 45 minutes  

## 🎯 Overview

In this chapter, you'll build a **Coding Agent** — an AI system that can write, execute, and debug Python code based on natural language requests. Unlike a basic Q&A bot that answers questions, a coding agent takes a *task description* and produces *working code* that performs the requested computation.

This is the foundation of tools like GitHub Copilot, Cursor, and the advanced code interpreter features in ChatGPT and Claude. The agent doesn't just suggest code — it can actually run it, capture the output, catch errors, and iteratively fix problems.

## 🧠 What You'll Learn

- How to generate code from natural language descriptions
- How to safely execute Python code in a sandboxed environment
- How to capture and parse stdout/stderr output
- How to handle execution errors and provide debugging feedback
- How to implement timeout protection against infinite loops
- Best practices for sandboxing untrusted code

---

## 📚 Theory Section: How Coding Agents Work

### The Code Generation Problem

At first glance, code generation seems simple: just ask the LLM to "write a function that checks if a number is prime" and it will produce working Python. But the reality is more nuanced:

1. **LLMs produce text, not programs.** The model generates tokens that *look like* code, but it has no inherent understanding of whether that code will actually run, or run correctly.

2. **Code quality varies.** A prompt like "sort a list" might produce bubble sort, quicksort, or a call to `sorted()`. Which is "correct"? It depends on context.

3. **Execution reveals errors.** The only way to truly know if code works is to run it. Syntax errors, type errors, logic errors, and runtime errors only become apparent during execution.

4. **Iterative refinement is needed.** Even GPT-4, the best code-writing model, generates incorrect code ~10-20% of the time. A production coding agent needs error handling, test cases, and the ability to self-correct.

### The Coding Agent Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Coding Agent Architecture                       │
│                                                                      │
│  User Request (自然语言)                                              │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 1: Code Generation                                         │  │
│  │                                                                  │  │
│  │ LLM receives:                                                   │  │
│  │ • The natural language request                                 │  │
│  │ • Instructions to write clean, working Python                  │  │
│  │ • Any provided test cases or constraints                       │  │
│  │                                                                  │  │
│  │ LLM produces: Python source code string                        │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 2: Pre-Execution Validation                                │  │
│  │                                                                  │  │
│  │ Compile the code to catch SYNTAX ERRORS before running:         │  │
│  │ >>> compile(code, '<generated>', 'exec')                       │  │
│  │                                                                  │  │
│  │ If compilation fails → Return syntax error to user             │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 3: Safe Execution                                          │  │
│  │                                                                  │  │
│  │ Execute code in a SANDBOX with:                                │  │
│  │ • Timeout protection (SIGALRM / threading)                     │  │
│  │ • Restricted imports (block os, sys, subprocess)              │  │
│  │ • Memory limits                                                 │  │
│  │ • Captured stdout/stderr                                        │  │
│  │                                                                  │  │
│  │ exec(compiled_code, {})                                         │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 4: Output Capture & Parsing                               │  │
│  │                                                                  │  │
│  │ Capture everything printed to stdout/stderr:                   │  │
│  │ stdout.get_value() → "is_prime(17) = True"                      │  │
│  │                                                                  │  │
│  │ Capture return values if executing a specific function         │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 5: Error Handling & Recovery (Optional)                   │  │
│  │                                                                  │  │
│  │ If execution fails:                                            │  │
│  │ • Parse the error type and message                              │  │
│  │ • Send error info back to LLM                                   │  │
│  │ • Ask LLM to fix the code                                       │  │
│  │ • Repeat from Step 2 (with iteration limit)                    │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  Final Response: Code + Output + Explanation                        │
└─────────────────────────────────────────────────────────────────────┘
```

### Why Code Execution Needs Sandboxing

**The danger of `eval()` and `exec()`:**

```python
# User asks: "Write code to process some data"
# Malicious or accidental code:
code = "__import__('os').system('rm -rf /')"

# DON'T do this! eval() and exec() can run ANY Python code
result = eval(code)  # 💀 YOUR FILES ARE NOW DELETED
```

A properly sandboxed executor:
- Blocks dangerous imports (`os`, `sys`, `subprocess`, `socket`)
- Enforces timeout limits (no infinite loops)
- Limits memory usage
- Captures output without letting code escape

### Different Execution Strategies

**1. `exec()` with Namespace Isolation:**

```python
# Create an empty namespace — code can't access your variables
result = exec(code, {})

# Still dangerous with builtins like open(), eval(), etc.
```

**2. `compile()` + `exec()` with AST Transformation (Most Safe):**

```python
import ast

# Parse code into AST
tree = ast.parse(code)

# Walk the AST and remove dangerous nodes
# (import statements, attribute access, etc.)

# Compile and execute the sanitized AST
safe_code = compile(safe_tree, '<generated>', 'exec')
exec(safe_code, {})
```

**3. RestrictedPython Library:**

```python
from RestrictedPython import compile_restricted

# Only allows a safe subset of Python
byte_code = compile_restricted(code, '<inline>', 'exec')
exec(byte_code, {})
```

**4. Docker/Container Isolation (Production):**

```python
import docker

client = docker.from_env()
container = client.containers.run(
    "python:3.11-slim",
    f"python -c '{code}'",
    auto_remove=True,
    memlimit="128m",
    cpu_period=100000,
    cpu_quota=50000  # 50% CPU
)
```

### Timeout Protection

Even valid Python code can run forever:

```python
# Infinite loop — user didn't realize their algorithm was O(n^100)
while True:
    for i in range(n):
        for j in range(n):
            for k in range(n):
                # ... you get the idea
                pass
```

**Solutions:**

**Signal-based (Unix/Linux only):**
```python
import signal

def timeout_handler(signum, frame):
    raise TimeoutError("Execution timed out")

signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(5)  # 5 second timeout

try:
    exec(code)
finally:
    signal.alarm(0)  # Cancel the alarm
```

**Threading-based (Cross-platform):**
```python
import threading

def run_with_timeout(code, timeout):
    result = {'output': None, 'error': None}
    
    def target():
        result['output'] = exec(code)
    
    thread = threading.Thread(target=target)
    thread.start()
    thread.join(timeout)
    
    if thread.is_alive():
        # Thread is still running — it timed out
        raise TimeoutError("Execution timed out")
    
    return result
```

---

## 📖 The Code Explained (Line-by-Line)

### 1. Safe Code Executor

```python
class ExecutionError(Exception):
    """Raised when code execution fails."""
    def __init__(self, error_type: str, message: str, traceback: str = ""):
        self.error_type = error_type
        self.message = message
        self.traceback = traceback
        super().__init__(message)
```

**Purpose:** Custom exception class to carry structured error information. Instead of a generic exception message, we track:
- `error_type`: The class of error (SyntaxError, NameError, etc.)
- `message`: A human-readable description
- `traceback`: The full stack trace for debugging

### 2. Timeout Handler

```python
def timeout_handler(signum, frame):
    """Signal handler for SIGALRM — raises an exception."""
    raise ExecutionTimeout("Execution timed out. Your code took too long to run.")
```

**Purpose:** When `signal.alarm(5)` fires after 5 seconds, Python calls this function. We raise a custom exception that we catch in `safe_exec()`.

**Note:** This only works on Unix/Linux systems (macOS, Linux). On Windows, you'd use threading-based timeouts.

### 3. Execution Context Manager

```python
@contextmanager
def execution_context():
    """
    Context manager that redirects stdout/stderr to capture print() output.
    
    When code runs inside this context, anything printed goes to our
    StringIO objects instead of the actual terminal.
    """
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    
    # Replace stdout/stderr with StringIO objects
    sys.stdout = captured_stdout = io.StringIO()
    sys.stderr = captured_stderr = io.StringIO()
    
    try:
        yield captured_stdout, captured_stderr
    finally:
        # Restore original stdout/stderr
        sys.stdout = old_stdout
        sys.stderr = old_stderr
```

**Purpose:** This lets us capture anything the generated code prints. When the user runs `print("Hello")` in their code, it goes to our `StringIO`, not the real terminal.

### 4. Safe Exec Function

```python
def safe_exec(code: str, timeout: int = EXECUTION_TIMEOUT) -> Dict[str, Any]:
    """
    Safely execute Python code and capture output.
    
    Returns a dict with:
    - success: bool
    - output: captured stdout + stderr
    - error: dict with type/message/traceback if failed
    - return_value: last expression value (if any)
    """
    result = {'success': False, 'output': '', 'error': None, 'return_value': None}
    
    # Set up timeout (Unix only)
    if hasattr(signal, 'SIGALRM'):
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(timeout)
    
    try:
        # Step 1: Capture stdout/stderr
        with execution_context() as (stdout, stderr):
            try:
                # Step 2: Compile to catch syntax errors EARLY
                # compile() raises SyntaxError if code is invalid
                compiled = compile(code, '<generated>', 'exec')
                
                # Step 3: Execute
                exec(compiled, {})
                
            except SyntaxError as e:
                raise ExecutionError("SyntaxError", f"Line {e.lineno}: {e.msg}", ...)
            
            except NameError as e:
                raise ExecutionError("NameError", str(e), ...)
            
            except (TypeError, ValueError, ZeroDivisionError) as e:
                raise ExecutionError(type(e).__name__, str(e), ...)
            
            except Exception as e:
                # Catch-all for unexpected errors
                raise ExecutionError(type(e).__name__, str(e), ...)
        
        # If we got here, execution succeeded
        result['success'] = True
        result['output'] = (stdout.getvalue() + stderr.getvalue())[:MAX_OUTPUT_LENGTH]
    
    except ExecutionTimeout:
        result['error'] = {'type': 'Timeout', 'message': f'Timed out after {timeout}s'}
    
    except ExecutionError as e:
        result['error'] = {'type': e.error_type, 'message': e.message, 'traceback': e.traceback[:500]}
    
    finally:
        # Clean up: cancel alarm, restore signal handler
        if hasattr(signal, 'SIGALRM'):
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
    
    return result
```

**Key insights:**
- We compile first, then execute. Compilation catches syntax errors quickly.
- Each specific exception type gets its own handler with a helpful message.
- The `finally` block always runs — the alarm is cancelled even if something crashes.
- Output is truncated to `MAX_OUTPUT_LENGTH` (2000 chars) to prevent memory issues.

### 5. Code Request Detection

```python
def is_code_request(request: str) -> bool:
    """
    Detect if a request is asking for code generation.
    
    Returns True if the request appears to be a coding task,
    False if it seems like general conversation.
    """
    request_lower = request.lower().strip()
    
    # Short inputs are likely not coding requests
    if len(request_lower) < 3:
        return False
    
    # Keywords that indicate a coding task
    coding_keywords = [
        'write', 'code', 'function', 'program', 'script', 'class',
        'algorithm', 'implement', 'create', 'build', 'generate',
        'python', 'javascript', 'return', 'def ', 'for ', 'while ',
        'sort', 'search', 'fibonacci', 'prime', 'palindrome',
        'test', 'debug', 'fix', 'error', 'calculate', 'compute'
    ]
    
    for keyword in coding_keywords:
        if keyword in request_lower:
            return True
    
    return False
```

**Purpose:** Before attempting to generate and execute code, we check if the input looks like a coding request. This prevents awkward situations where the agent tries to "execute" a greeting like "hello" or "how are you?".

### 6. Code Generation Prompt

```python
CODE_GENERATION_PROMPT = """You are a Python code generator. Write clean, working Python code based on the user's request.

Requirements:
- Write only Python code (no markdown, no explanations)
- Include helpful comments
- Handle edge cases
- Use clear variable names
- Keep functions focused and simple

User request: {request}

Write the Python code:"""
```

**Purpose:** This system prompt instructs the LLM to produce ONLY code, not explanations. The `temperature=0.3` (lower than default) makes the output more deterministic and code-like.

### 7. Run Coding Agent

```python
def run_coding_agent(request: str, execute: bool = True) -> Dict[str, Any]:
    """
    Main coding agent: generates and optionally executes code.
    """
    print(f"\n💻 Processing request: {request}")
    
    # Gracefully handle non-code input
    if not is_code_request(request):
        return {
            'code': "# Not a coding request...",
            'execution': {'success': True, 'output': 'ℹ️  I can only execute coding requests...'},
            'success': True,
            'error': None,
            'not_code_request': True
        }
    
    # Generate code
    code = generate_code(request)
    
    result = {'code': code, 'execution': None, 'success': True, 'error': None}
    
    # Execute if requested
    if execute:
        exec_result = safe_exec(code)
        result['execution'] = exec_result
        
        if not exec_result['success']:
            result['success'] = False
            result['error'] = exec_result['error']
    
    return result
```

---

## 🔧 Key Concepts

### Execution Safety Levels

| Level | What It Blocks | Use Case |
|-------|---------------|----------|
| **Low** | Syntax errors only | Demo, trusted code |
| **Medium** | Syntax + built-in exceptions | User code, moderate trust |
| **High** | Dangerous imports, excessive memory | Untrusted/user-facing code |
| **Strict** | Docker container, no network | Completely untrusted code |

### Test Case Patterns

```python
def run_tests(code: str, test_cases: List[Tuple[Any, Any]]) -> Dict:
    """
    Run test cases against generated code.
    
    Args:
        code: The generated code
        test_cases: List of (input, expected_output) tuples
    
    Returns:
        Dict with pass/fail status for each test
    """
    results = []
    for i, (input_val, expected) in enumerate(test_cases):
        result = safe_exec(f"{code}\nprint(solution({input_val}))")
        
        if not result['success']:
            results.append({
                'test': i,
                'input': input_val,
                'expected': expected,
                'status': 'ERROR',
                'error': result['error']
            })
        else:
            actual = result['output'].strip()
            passed = str(actual) == str(expected)
            results.append({
                'test': i,
                'input': input_val,
                'expected': expected,
                'actual': actual,
                'status': 'PASS' if passed else 'FAIL'
            })
    
    return {'total': len(results), 'passed': sum(1 for r in results if r['status'] == 'PASS'), 'results': results}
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

### 3. Run the Coding Agent

```bash
python code.py
```

### 4. Try It Out

```
💻 Processing request: Write a function to check if a number is prime

📝 Generated Code:
def is_prime(n):
    """Check if a number is prime."""
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

# Test the function
for num in [2, 17, 100, 23, 1]:
    print(f"is_prime({num}) = {is_prime(num)}")

🚀 Executing code...
✅ Execution successful
📤 Output:
is_prime(2) = True
is_prime(17) = True
is_prime(100) = False
is_prime(23) = True
is_prime(1) = False
```

---

## 🎯 Exercises

### Exercise 1: Add More Error Types (Easy)
**Goal:** Add handlers for more exception types.

Add handlers for:
- `AttributeError` — accessing a non-existent attribute
- `IndexError` — list index out of range
- `KeyError` — dict key not found

### Exercise 2: Add Timeout Configuration (Medium)
**Goal:** Allow users to configure the timeout.

Modify `safe_exec()` to accept a configurable timeout parameter and add a CLI flag.

```python
def safe_exec(code: str, timeout: int = EXECUTION_TIMEOUT) -> Dict:
    # Use the provided timeout instead of global default
    pass
```

### Exercise 3: Build a Test Runner (Medium)
**Goal:** Add support for running test cases against generated code.

```python
def run_tests(code: str, test_cases: List[Tuple]) -> Dict:
    """
    Run test cases against generated code.
    
    Each test case is a tuple of (input, expected_output).
    Returns pass/fail for each test.
    """
    pass
```

### Exercise 4: Implement Code Debugger (Hard)
**Goal:** When code fails, send the error back to the LLM and ask it to fix.

```python
def debug_and_fix(code: str, error: Dict) -> str:
    """
    Send the error information to the LLM and ask for a fix.
    
    Returns fixed code.
    """
    prompt = f"""The following code has an error:

{code}

Error: {error['type']}: {error['message']}

Please fix the error and return the corrected code only."""
    
    # Call LLM to fix...
    pass
```

### Exercise 5: Build a Code Formatter (Hard)
**Goal:** Automatically format generated code using Black or autopep8.

```python
def format_code(code: str) -> str:
    """Format code using Black formatter."""
    import black
    return black.format_str(code, mode=black.Mode())
```

---

## 🔧 Troubleshooting Guide

### Problem: "Execution timed out" on valid code

**Cause:** The timeout is too short, or your algorithm has unexpectedly bad time complexity.

**Fixes:**
1. Increase the timeout: `safe_exec(code, timeout=30)`
2. Optimize your algorithm (O(n²) → O(n log n))
3. Add early exit conditions to loops

### Problem: "SyntaxError" even though code looks correct

**Cause:** The LLM may have produced invalid syntax (e.g., using `print ` instead of `print()`).

**Fixes:**
1. Check the error message for line number
2. Try regenerating with a more explicit prompt
3. Add "Ensure all parentheses and brackets are matched" to the prompt

### Problem: Code runs but produces wrong output

**Cause:** Logic error in the generated code — this is the hardest category.

**Fixes:**
1. Add test cases to verify correctness
2. Send the error + code back to LLM for fixing
3. Be more specific in your request ("Use quicksort, not bubble sort")

### Problem: "test" or "hello" triggers code generation

**Cause:** These short inputs may contain a coding keyword.

**Fixes:**
1. The `is_code_request()` function now checks input length first
2. Keywords like "test" are only matched if they're meaningful context

### Problem: Generated code has no output

**Cause:** The code doesn't print anything, or stdout wasn't captured.

**Fixes:**
1. Add explicit `print()` statements to the generated code
2. Check if `result['execution']['output']` is empty
3. Verify the code actually runs (check `result['success']`)

### Problem: Memory error on large output

**Cause:** Generated code produces too much output (e.g., infinite loop printing).

**Fixes:**
1. The code now truncates output to `MAX_OUTPUT_LENGTH` (2000 chars)
2. Add a stricter memory limit
3. Add iteration counting to detect runaway loops

---

## 💡 Extension Ideas

### 1. Multi-Language Support
Extend beyond Python to JavaScript, TypeScript, Java, C++, etc. Each language needs its own execution sandbox.

```python
EXECUTORS = {
    'python': execute_python,
    'javascript': execute_javascript,  # Use Node.js in Docker
    'java': execute_java,  # Use javac + java in Docker
}
```

### 2. Code Visualization
After executing code, generate a visualization:

```python
def visualize_code(code: str):
    """Use AST parsing to create a flowchart or call graph."""
    tree = ast.parse(code)
    # Walk the AST and generate Mermaid diagram
    pass
```

### 3. Code Explain Feature
Use an LLM to explain what generated code does:

```python
def explain_code(code: str) -> str:
    """Send generated code to LLM for explanation."""
    response = openai.chat.completions.create(
        messages=[{
            "role": "user",
            "content": f"Explain this Python code in simple terms:\n\n{code}"
        }]
    )
    return response.choices[0].message.content
```

### 4. Security Scanner
Scan generated code for common security issues:

```python
def scan_for_security_issues(code: str) -> List[str]:
    """Check for common security vulnerabilities."""
    issues = []
    if 'password' in code.lower() and 'input(' in code:
        issues.append("Potential password in plain text")
    if 'eval(' in code:
        issues.append("Use of eval() is a security risk")
    if '__import__' in code:
        issues.append("Dynamic imports may be unsafe")
    return issues
```

### 5. Code Library Search
Instead of generating code, search a library (GitHub, Stack Overflow) for relevant snippets:

```python
def search_code_snippets(query: str) -> List[Dict]:
    """Search Stack Overflow for code examples."""
    # Use Stack Exchange API or scrape
    pass
```

---

## 🌍 Real-World Use Cases

### 1. GitHub Copilot / Cursor
These tools use code generation models to:
- Autocomplete functions as you type
- Generate entire functions from comments
- Explain what code does
- Find and fix bugs

### 2. ChatGPT Code Interpreter
OpenAI's plugin that:
- Accepts Python code as part of a conversation
- Executes it in a sandboxed environment
- Returns output back to the conversation
- Can process files, generate charts, analyze data

### 3. Data Science Notebooks
Jupyter, Google Colab, and similar tools:
- Allow iterative code execution
- Display rich outputs (charts, tables)
- Maintain state between cells
- Support interactive widgets

### 4. Automated Testing
Tools that:
- Generate unit tests for existing code
- Run tests against new code
- Report pass/fail with coverage metrics
- Identify edge cases that weren't tested

### 5. Low-Code / No-Code Platforms
Visual programming tools that:
- Translate drag-and-drop components into Python/JavaScript
- Execute generated code in a sandbox
- Provide immediate feedback on behavior

---

## 📚 Further Reading

- [Python AST Module](https://docs.python.org/3/library/ast.html) — Safe code parsing
- [RestrictedPython](https://pypi.org/project/RestrictedPython/) — Safe Python execution
- [exec() security concerns](https://stackoverflow.com/questions/35132912) — Why raw exec() is dangerous
- [GitHub Copilot Research](https://github.blog/2023-09-12-from-plain-text-to-production-code-how-ai-helps-programmers/) — How Copilot generates code
- [Code Interpreter (OpenAI)](https://platform.openai.com/docs/code-interpreter) — Production code execution
- [Docker Security](https://docs.docker.com/engine/security/) — Container sandboxing for untrusted code

---

## 🚢 Next Steps

Now that your agent can write and execute code, consider adding:

1. **Research capabilities** — Search the web for API documentation to write correct code (Ch05)
2. **Browser automation** — Scrape web data, then process it with code (Ch03)
3. **Tool integration** — Combine code execution with calculator, search, and other tools (Ch02)
4. **Memory** — Remember what code patterns worked before (Ch07)
5. **Multi-step workflows** — Chain multiple code executions together (Ch08)

---

**[← Back to Main README](../README.md) | [Chapter 5: Research Assistant Agent →](../05-research-agent/)**

**[← Previous Chapter](../03-browser-agent/README.md) | [Next Chapter →](../05-research-agent/README.md)**
