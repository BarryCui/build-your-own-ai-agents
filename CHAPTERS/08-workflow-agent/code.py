"""
Chapter 8: Workflow Automation Agent
======================================

An AI agent that executes multi-step workflows with planning,
branching, and error handling.

This agent takes a complex task, breaks it down into steps using
an LLM, then executes each step in sequence while maintaining
shared state. If a step fails, it can retry or adapt.

What you'll learn:
- Defining workflows as structured sequences of steps
- Building an execution engine with state management
- Using LLMs to plan and adapt workflows
- Implementing error handling and recovery

Usage:
    python code.py

Requirements:
    pip install openai

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key
"""

import os
import json
import time
from typing import List, Dict, Callable, Optional, Any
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


# ============================================
# Workflow Components
# ============================================

class StepStatus(Enum):
    """Status of a workflow step execution."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class WorkflowStep:
    """
    A single step in a workflow.
    
    Attributes:
        name: Human-readable name for the step
        description: What this step does
        action: The function to execute (takes state, returns result)
        condition: Optional function that returns True if step should run
        max_retries: How many times to retry on failure (default: 2)
    """
    name: str
    description: str
    action: Callable[[Dict], Any]
    condition: Optional[Callable[[Dict], bool]] = None
    max_retries: int = 2


@dataclass
class StepResult:
    """Result of executing a workflow step."""
    step_name: str
    status: StepStatus
    output: Any = None
    error: Optional[str] = None
    attempts: int = 1
    duration_ms: float = 0


@dataclass
class WorkflowResult:
    """Result of executing an entire workflow."""
    success: bool
    task: str
    steps: List[StepResult] = field(default_factory=list)
    final_output: Any = None
    total_duration_ms: float = 0
    error: Optional[str] = None


# ============================================
# Workflow Engine
# ============================================

class WorkflowEngine:
    """
    Executes workflows consisting of multiple steps.
    
    The engine:
    1. Maintains shared state between steps
    2. Evaluates step conditions before execution
    3. Handles retries on failure
    4. Collects results from each step
    5. Provides real-time progress updates
    
    Usage:
        engine = WorkflowEngine(steps=[
            WorkflowStep("Step 1", my_action_1),
            WorkflowStep("Step 2", my_action_2),
        ])
        result = engine.execute("my task")
    """
    
    def __init__(self, steps: List[WorkflowStep], name: str = "Workflow"):
        """
        Initialize the workflow engine.
        
        Args:
            steps: List of WorkflowStep objects defining the workflow
            name: Human-readable name for this workflow
        """
        self.steps = steps
        self.name = name
        self.state: Dict[str, Any] = {}
        self.callbacks: List[Callable[[str, StepStatus, Any], None]] = []
    
    def add_callback(self, callback: Callable[[str, StepStatus, Any], None]):
        """
        Add a callback for real-time progress updates.
        
        The callback receives: (step_name, status, output/error)
        
        Args:
            callback: Function to call on status changes
        """
        self.callbacks.append(callback)
    
    def _notify_callbacks(self, step_name: str, status: StepStatus, output: Any = None):
        """Send status update to all callbacks."""
        for callback in self.callbacks:
            try:
                callback(step_name, status, output)
            except Exception as e:
                print(f"Callback error: {e}")
    
    def execute(self, initial_input: Any, max_total_retries: int = 3) -> WorkflowResult:
        """
        Execute the workflow from start to finish.
        
        Args:
            initial_input: The input data/task for the workflow
            max_total_retries: Maximum retry attempts for entire workflow
        
        Returns:
            WorkflowResult containing all step results and final output
        """
        start_time = time.time()
        self.state = {"input": initial_input, "task": str(initial_input)}
        step_results: List[StepResult] = []
        
        self._notify_callbacks(self.name, StepStatus.RUNNING, "Starting workflow")
        
        for step in self.steps:
            # Check condition
            if step.condition and not step.condition(self.state):
                result = StepResult(
                    step_name=step.name,
                    status=StepStatus.SKIPPED,
                    output="Skipped due to condition"
                )
                step_results.append(result)
                self._notify_callbacks(step.name, StepStatus.SKIPPED, result.output)
                continue
            
            # Execute step with retries
            result = self._execute_step(step)
            step_results.append(result)
            
            if result.status == StepStatus.FAILED:
                self._notify_callbacks(step.name, StepStatus.FAILED, result.error)
                # Workflow failed - return what we have
                return WorkflowResult(
                    success=False,
                    task=str(initial_input),
                    steps=step_results,
                    error=f"Step '{step.name}' failed: {result.error}",
                    total_duration_ms=(time.time() - start_time) * 1000
                )
            
            # Update state with step output
            self.state[step.name] = result.output
            self._notify_callbacks(step.name, StepStatus.COMPLETED, result.output)
        
        # All steps completed
        total_duration = (time.time() - start_time) * 1000
        
        return WorkflowResult(
            success=True,
            task=str(initial_input),
            steps=step_results,
            final_output=self.state,
            total_duration_ms=total_duration
        )
    
    def _execute_step(self, step: WorkflowStep) -> StepResult:
        """
        Execute a single step with retry logic.
        
        Args:
            step: The step to execute
        
        Returns:
            StepResult with the outcome
        """
        attempts = 0
        last_error = None
        
        while attempts <= step.max_retries:
            attempts += 1
            step_start = time.time()
            
            self._notify_callbacks(step.name, StepStatus.RUNNING, f"Attempt {attempts}")
            
            try:
                output = step.action(self.state)
                duration = (time.time() - step_start) * 1000
                
                return StepResult(
                    step_name=step.name,
                    status=StepStatus.COMPLETED,
                    output=output,
                    attempts=attempts,
                    duration_ms=duration
                )
                
            except Exception as e:
                last_error = str(e)
                duration = (time.time() - step_start) * 1000
                
                if attempts <= step.max_retries:
                    self._notify_callbacks(
                        step.name, 
                        StepStatus.RETRYING, 
                        f"Failed (attempt {attempts}), retrying..."
                    )
                    time.sleep(0.5)  # Brief pause before retry
                else:
                    self._notify_callbacks(
                        step.name, 
                        StepStatus.FAILED, 
                        f"Failed after {attempts} attempts: {last_error}"
                    )
        
        # All retries exhausted
        return StepResult(
            step_name=step.name,
            status=StepStatus.FAILED,
            error=last_error,
            attempts=attempts
        )


# ============================================
# LLM-Guided Workflow Planner
# ============================================

class PlanningWorkflowAgent:
    """
    An AI agent that uses an LLM to plan and execute workflows.
    
    Unlike hardcoded workflows, this agent:
    1. Asks the LLM to analyze the task
    2. Generates a custom plan for the task
    3. Executes the plan step by step
    4. Can adapt the plan based on results
    
    This is more flexible but requires more LLM calls.
    """
    
    def __init__(self):
        self.callbacks: List[Callable] = []
    
    def add_callback(self, callback: Callable):
        """Add progress callback."""
        self.callbacks.append(callback)
    
    def _notify(self, message: str, data: Any = None):
        for cb in self.callbacks:
            try:
                cb(message, data)
            except Exception:
                pass
    
    def _call_llm(self, prompt: str) -> str:
        """Make an LLM call with fallback for demo mode."""
        if not client:
            return self._demo_llm_response(prompt)
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful workflow planning assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"
    
    def _demo_llm_response(self, prompt: str) -> str:
        """Generate demo responses without API key."""
        prompt_lower = prompt.lower()
        
        if "break down" in prompt_lower or "plan" in prompt_lower:
            return """Based on your task, here are the steps I'll take:

1. **Analyze**: Understand the core request and identify key components
2. **Research**: Gather necessary information for each component
3. **Process**: Apply AI capabilities to each part
4. **Compile**: Combine results into a cohesive output
5. **Review**: Verify the output meets the original request

Shall I proceed with this plan?"""
        
        if "analyze" in prompt_lower:
            return "I've analyzed the task and identified the key objectives. Moving to the next step..."
        
        if "research" in prompt_lower:
            return "I've gathered relevant information. Proceeding with processing..."
        
        if "process" in prompt_lower:
            return "I've applied the necessary processing to the information."
        
        if "compile" in prompt_lower:
            return "I've compiled all results into a comprehensive output."
        
        if "review" in prompt_lower:
            return "I've verified the output. Task complete!"
        
        return "Continuing with task execution..."
    
    def execute_task(self, task: str) -> str:
        """
        Execute a complex task using AI-guided workflow.
        
        Args:
            task: The user's task description
        
        Returns:
            Final output from the workflow
        """
        results = []
        
        # Step 1: Analyze and plan
        self._notify("planning", "Analyzing task and creating plan...")
        plan_prompt = f"""Break down this task into clear steps:
        
Task: {task}

Provide a numbered list of steps (3-6 steps) that would accomplish this task.
Be specific about what each step involves."""
        
        plan = self._call_llm(plan_prompt)
        results.append(f"📋 **Plan**:\n{plan}\n")
        self._notify("plan_created", plan)
        
        # Step 2: Execute each step conceptually
        step_prompts = [
            ("Analyzing task requirements...", f"Analyze this task and identify the key objectives: {task}"),
            ("Researching components...", f"What information would you need to research for: {task}?"),
            ("Processing information...", f"Process and analyze the information for: {task}"),
            ("Compiling results...", f"Compile the results for: {task}"),
            ("Reviewing and finalizing...", f"Review and finalize: {task}"),
        ]
        
        for step_name, step_prompt in step_prompts:
            self._notify("step_start", step_name)
            time.sleep(0.3)  # Simulate processing
            step_result = self._call_llm(step_prompt)
            results.append(f"**{step_name}**\n{step_result}\n")
            self._notify("step_complete", step_name)
        
        # Step 3: Final compilation
        self._notify("finalizing", "Creating final output...")
        final_output = "\n".join(results)
        
        self._notify("complete", final_output)
        return final_output


# ============================================
# Pre-Built Workflow Templates
# ============================================

def create_research_workflow(task: str, state: Dict) -> str:
    """Simulate a research workflow step."""
    time.sleep(0.5)
    return f"Research completed for: {task[:50]}..."


def create_analysis_workflow(task: str, state: Dict) -> str:
    """Simulate an analysis workflow step."""
    time.sleep(0.5)
    return f"Analysis complete. Key findings identified."


def create_report_workflow(task: str, state: Dict) -> str:
    """Simulate a report writing workflow step."""
    time.sleep(0.5)
    return f"Report compiled from research and analysis."


def build_research_workflow() -> WorkflowEngine:
    """
    Build a simple research workflow.
    
    This workflow demonstrates chaining multiple steps together,
    where each step's output becomes part of the next step's context.
    """
    steps = [
        WorkflowStep(
            name="Understand Task",
            description="Parse and understand the research request",
            action=lambda s: f"Understood: {s.get('task', 'No task')}"
        ),
        WorkflowStep(
            name="Plan Research",
            description="Create a research plan",
            action=lambda s: "Plan: Identify sources → Gather info → Analyze → Report"
        ),
        WorkflowStep(
            name="Gather Information",
            description="Search for relevant information",
            action=lambda s: "Found 5 relevant sources"
        ),
        WorkflowStep(
            name="Analyze Findings",
            description="Analyze and synthesize the information",
            action=lambda s: "Analysis complete: 3 key insights identified"
        ),
        WorkflowStep(
            name="Write Report",
            description="Compile findings into a report",
            action=lambda s: "Report written with comprehensive findings"
        ),
    ]
    
    return WorkflowEngine(steps, name="Research Workflow")


# ============================================
# Interactive Demo
# ============================================

def demo_workflow_execution():
    """Demonstrate the workflow engine with a simple task."""
    print("=" * 60)
    print("🤖 Workflow Automation Agent - Chapter 8 Demo")
    print("=" * 60)
    print()
    
    # Create the workflow
    workflow = build_research_workflow()
    
    # Add a callback for progress updates
    def progress_callback(step_name: str, status: StepStatus, output: Any):
        status_icon = {
            StepStatus.PENDING: "⏳",
            StepStatus.RUNNING: "🔄",
            StepStatus.COMPLETED: "✅",
            StepStatus.SKIPPED: "⏭️",
            StepStatus.FAILED: "❌",
            StepStatus.RETRYING: "🔁",
        }.get(status, "❓")
        
        print(f"  {status_icon} {step_name}: {status.value}")
        if output and status == StepStatus.COMPLETED:
            print(f"     → {output}")
    
    workflow.add_callback(progress_callback)
    
    # Execute the workflow
    print("Executing Research Workflow...")
    print("-" * 40)
    
    result = workflow.execute("Research the latest developments in AI agents")
    
    print("-" * 40)
    print(f"\nWorkflow {'SUCCESS ✅' if result.success else 'FAILED ❌'}")
    print(f"Total time: {result.total_duration_ms:.0f}ms")
    print(f"Steps completed: {len([s for s in result.steps if s.status == StepStatus.COMPLETED])}/{len(result.steps)}")


def demo_planning_agent():
    """Demonstrate the LLM-guided planning agent."""
    print("\n" + "=" * 60)
    print("🤖 Planning Agent - Dynamic Workflow")
    print("=" * 60)
    print()
    
    agent = PlanningWorkflowAgent()
    
    def progress_callback(message: str, data: Any):
        if message == "planning":
            print(f"📋 {data}")
        elif message == "step_start":
            print(f"  🔄 {data}")
        elif message == "step_complete":
            print(f"  ✅ {data}")
        elif message == "complete":
            print(f"\n📦 Final Output:\n{data}")
    
    agent.add_callback(progress_callback)
    
    print("Task: Research and summarize the latest in AI automation\n")
    
    result = agent.execute_task("Research and summarize the latest in AI automation")
    print("\n" + result)


def chat_with_workflow():
    """Interactive chat that uses the workflow agent."""
    print("\n" + "=" * 60)
    print("💬 Interactive Workflow Chat")
    print("=" * 60)
    print()
    print("Enter a complex task and I'll break it down and execute it!")


# ============================================
# workflow_agent - The main function for this chapter
# ============================================

def workflow_agent(task: str) -> str:
    """
    Workflow Automation Agent - executes multi-step workflows.
    Chains multiple operations with state passing between steps.
    
    Args:
        task: Task description that triggers workflow execution
    
    Returns:
        Final workflow result
    """
    print(f"⚙️  Executing workflow: {task}", flush=True)
    
    agent = PlanningWorkflowAgent()
    
    result = agent.execute_task(task)
    
    return f"✅ Workflow completed:\n\n{result}"


# ============================================
# Run the Agent
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        result = workflow_agent(task)
        print(result)
    else:
        print("""
╔═══════════════════════════════════════════════════════════╗
║  Chapter 8: Workflow Automation Agent                      ║
║                                                           ║
║  This chapter demonstrates:                                ║
║  1. Workflow engine with step execution                    ║
║  2. LLM-guided planning agent                              ║
║  3. Multi-step task completion                             ║
╚═══════════════════════════════════════════════════════════╝
    """)
        
        # Run both demos
        demo_workflow_execution()
        demo_planning_agent()
        
        # Interactive mode
        print("\n" + "="*60)
        response = input("\nRun interactive chat? (y/n): ").strip().lower()
        if response == 'y':
            chat_with_workflow()
