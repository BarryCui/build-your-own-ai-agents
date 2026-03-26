#!/usr/bin/env python3
"""
Chapter 04: Coding Agent
=========================

A coding agent that writes, tests, and autonomously executes Python code.

This agent takes natural language coding requests and:
1. Understands what code to write
2. Generates the code
3. Executes it safely
4. Returns the output or error

THEORY: How Code Generation Works
---------------------------------
Large Language Models can generate code because they've seen millions of examples
during training. When you ask "write a function to sort a list", the model
predicts what tokens would come after based on similar examples it learned.

KEY INSIGHT: Code generation ≠ Code understanding
The model can GENERATE code even if it doesn't fully understand what it generates.
This is why testing and error handling are critical.

Run:
    python3 code.py
    python3 code.py "print('Hello World')"
"""

import sys
import io
import traceback
import signal
from typing import Dict, Any

# ============================================
# SECTION 1: CODE EXECUTION SANDBOX
# ============================================
# THEORY: Why sandboxing matters
# When executing user code, we MUST isolate it from our program.
# Otherwise, malicious code could delete files, steal data, etc.
# 
# Simple sandboxing techniques:
# - Redirect stdout to capture print() output
# - Limit execution time (timeout)
# - Restrict available builtins
# 
# LIMITATION: Python's exec() has NO true sandbox.
# For production, use Docker containers or WASM sandboxes.

class ExecutionTimeout(Exception):
    """Raised when code takes too long to execute."""
    pass

class ExecutionError(Exception):
    """Raised when code execution fails."""
    pass

def timeout_handler(signum, frame):
    """Signal handler for timeout."""
    raise ExecutionTimeout("Code execution timed out")

def is_code_request(text: str) -> bool:
    """
    Check if input looks like a coding request, not general conversation.
    
    THEORY: We use heuristics because we don't have a full LLM here.
    In production, you'd use an LLM to classify intent.
    
    KEY INSIGHT: This is a simple heuristic. Real code agents use
    more sophisticated intent detection.
    """
    code_indicators = [
        'def ', 'class ', 'import ', 'from ',  # Python keywords
        'print(', 'return ',  # Common functions
        'if ', 'for ', 'while ',  # Control flow
        '+=', '-=', '==', '!=',  # Operators
        '=>', '->',  # Arrow functions (JS/Rust)
        'function ', 'const ', 'let ', 'var ',  # JS keywords
        '{', '}', '()', ';',  # Syntax patterns
    ]
    return any(indicator in text for indicator in code_indicators)

EXECUTION_TIMEOUT = 5  # seconds

def safe_exec(code: str, timeout: int = EXECUTION_TIMEOUT) -> Dict[str, Any]:
    """
    Safely execute Python code and capture output.
    
    THEORY: How we capture stdout
    We redirect sys.stdout to a StringIO buffer before execution.
    After execution, we restore the original stdout.
    
    THEORY: Why we use compile() first
    compile() checks syntax BEFORE execution.
    This lets us return a clean error message instead of crashing.
    
    Args:
        code: Python code to execute
        timeout: Max seconds to run (default 5)
    
    Returns:
        Dict with 'success', 'output', 'error', 'traceback'
    """
    # Set up timeout
    old_handler = signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout)
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = captured = io.StringIO()
    
    result = {
        'success': False,
        'output': '',
        'error': None,
        'traceback': None,
        'type': None
    }
    
    try:
        # Compile first to catch syntax errors
        compiled = compile(code, '<user_code>', 'exec')
        
        # Execute with empty globals (safe - no access to our variables)
        exec_globals = {'__builtins__': {'print': print, 'range': range, 'len': len, 'str': str, 'int': int, 'float': float, 'list': list, 'dict': dict, 'set': set, 'tuple': tuple, 'True': True, 'False': False, 'None': None}}
        exec(compiled, exec_globals)
        
        # Success!
        result['success'] = True
        result['output'] = captured.getvalue()
        
    except SyntaxError as e:
        result['type'] = 'SyntaxError'
        result['error'] = f"Syntax error: {e}"
        result['traceback'] = traceback.format_exc()
        
    except NameError as e:
        result['type'] = 'NameError'
        result['error'] = f"Name error: {e}"
        result['traceback'] = traceback.format_exc()
        
    except Exception as e:
        result['type'] = type(e).__name__
        result['error'] = str(e)
        result['traceback'] = traceback.format_exc()
        
    finally:
        # Restore stdout
        sys.stdout = old_stdout
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old_handler)
    
    return result

def coding_agent(code: str) -> str:
    """
    Main entry point for the coding agent.
    
    Takes code input, validates it, executes it, returns result.
    
    THEORY: Agent loop
    1. Validate input (is this code?)
    2. Execute code
    3. Format result
    4. Return to user
    
    Args:
        code: Code to execute
    
    Returns:
        Formatted result string
    """
    # Check if input looks like code
    if not is_code_request(code):
        return "ℹ️ This doesn't look like code. Try: print(2+2)"
    
    print(f"💻 Executing code ({len(code)} chars)...", flush=True)
    
    result = safe_exec(code)
    
    if result['success']:
        output = result.get('output', '')
        return f"✅ Execution successful\n\n📤 Output:\n{output}"
    else:
        return f"❌ Execution failed: {result['error']}\n\n{result.get('traceback', '')}"

def coding_chat_loop():
    """
    Interactive chat loop for testing the coding agent.
    
    THEORY: REPL (Read-Eval-Print Loop)
    This is how most Python interpreters work:
    - Read input
    - Evaluate
    - Print result
    - Loop
    """
    print("🧑‍💻 Coding Agent - Interactive Mode")
    print("=" * 40)
    print("Type Python code and press Enter to execute.")
    print("Type 'exit' or 'quit' to stop.")
    print()
    
    while True:
        try:
            user_input = input(">>> ")
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("👋 Goodbye!")
                break
            
            result = coding_agent(user_input)
            print(result)
            print()
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break

# ============================================
# SECTION 2: CLI ENTRY POINT
# ============================================

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Run single command
        code = " ".join(sys.argv[1:])
        result = coding_agent(code)
        print(result)
    else:
        # Run interactive mode
        coding_chat_loop()
