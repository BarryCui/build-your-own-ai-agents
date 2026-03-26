"""
Chapter 10: Autonomous Decision Agent
=======================================

The most sophisticated agent type: one that can set goals,
make decisions, take actions, and adapt autonomously.

Unlike reactive agents that respond to single prompts, autonomous
agents can:
1. Accept complex, high-level goals
2. Break goals into actionable plans
3. Execute plans with decision-making at each step
4. Observe results and adapt their approach
5. Know when to stop (goal achieved or impossible)

This is the architecture behind systems like AutoGPT and
advanced AI assistants that can complete multi-step tasks.

What you'll learn:
- Goal decomposition using LLMs
- The think-act-observe-adapt loop
- Safety guardrails for autonomous action
- Knowing when to stop

Usage:
    python code.py

Requirements:
    pip install openai

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key
"""

import os
import time
import json
from typing import List, Dict, Optional, Tuple, Any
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

# Autonomous agent settings
MAX_ITERATIONS = 10  # Maximum steps before forcing stop
MAX_TOKENS_PER_RESPONSE = 400
TEMPERATURE = 0.7

# Safety settings
BLOCKED_PATTERNS = ["delete", "destroy", "sudo", "rm -rf", "drop table"]
CONFIRMATION_PATTERNS = ["book", "purchase", "buy", "send email", "submit", "confirm"]
SAFE_PATTERNS = ["search", "look up", "find", "read", "check", "get", "retrieve"]


# ============================================
# Safety and Permissions
# ============================================

class SafetyLevel(Enum):
    """Safety levels for agent actions."""
    SAFE = "safe"              # Read-only, no risk
    CAUTION = "caution"        # Non-destructive changes
    CONFIRM = "confirm"        # Needs human approval
    BLOCKED = "blocked"        # Not allowed


@dataclass
class SafetyResult:
    """Result of a safety check."""
    level: SafetyLevel
    message: str
    approved: bool
    requires_confirmation: bool = False


class SafetyGuard:
    """
    Safety guardrails for autonomous agent actions.
    
    An autonomous agent can cause harm if not properly constrained.
    This class implements safety checks to prevent dangerous actions
    while allowing beneficial ones.
    
    In production, you'd want more sophisticated checks including:
    - Rate limiting
    - Cost controls
    - Audit logging
    - Human-in-the-loop for sensitive operations
    """
    
    def __init__(self):
        self.action_log: List[Dict] = []
        self.total_cost_estimate = 0.0
    
    def check_action(self, action: str, context: Optional[Dict] = None) -> SafetyResult:
        """
        Check if an action is safe to execute.
        
        Args:
            action: The proposed action description
            context: Optional context about the action
        
        Returns:
            SafetyResult with approval status
        """
        action_lower = action.lower()
        
        # Check for blocked patterns
        for pattern in BLOCKED_PATTERNS:
            if pattern in action_lower:
                self._log_action(action, SafetyLevel.BLOCKED, "Blocked pattern detected")
                return SafetyResult(
                    level=SafetyLevel.BLOCKED,
                    message=f"Action blocked: Contains potentially harmful pattern '{pattern}'",
                    approved=False
                )
        
        # Check for confirmation-required patterns
        for pattern in CONFIRMATION_PATTERNS:
            if pattern in action_lower:
                self._log_action(action, SafetyLevel.CONFIRM, "Requires confirmation")
                return SafetyResult(
                    level=SafetyLevel.CONFIRM,
                    message=f"Action requires human confirmation: '{pattern}' detected",
                    approved=False,
                    requires_confirmation=True
                )
        
        # Check for safe patterns
        for pattern in SAFE_PATTERNS:
            if pattern in action_lower:
                self._log_action(action, SafetyLevel.SAFE, "Approved as safe")
                return SafetyResult(
                    level=SafetyLevel.SAFE,
                    message="Action approved (read-only operation)",
                    approved=True
                )
        
        # Default to caution for unknown actions
        self._log_action(action, SafetyLevel.CAUTION, "Default caution")
        return SafetyResult(
            level=SafetyLevel.CAUTION,
            message="Action approved with caution (unknown category)",
            approved=True
        )
    
    def _log_action(self, action: str, level: SafetyLevel, reason: str):
        """Log an action for audit purposes."""
        self.action_log.append({
            "action": action,
            "level": level.value,
            "reason": reason,
            "timestamp": time.time()
        })


# ============================================
# Agent Loop Components
# ============================================

class AgentPhase(Enum):
    """Phases of the autonomous agent loop."""
    THINKING = "thinking"
    PLANNING = "planning"
    ACTING = "acting"
    OBSERVING = "observing"
    ADAPTING = "adapting"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"


@dataclass
class AgentStep:
    """A single step in the agent's execution."""
    iteration: int
    phase: AgentPhase
    thought: str
    action: Optional[str] = None
    result: Optional[str] = None
    safety_level: Optional[SafetyLevel] = None
    duration_ms: float = 0


@dataclass
class AgentResult:
    """Final result of the autonomous agent execution."""
    success: bool
    goal: str
    steps: List[AgentStep] = field(default_factory=list)
    final_output: Optional[str] = None
    total_duration_ms: float = 0
    iterations: int = 0
    stop_reason: str = ""


# ============================================
# Autonomous Decision Agent
# ============================================

class AutonomousAgent:
    """
    An AI agent that can autonomously decide and act to achieve goals.
    
    The agent loop follows the classic observe-orient-decide-act (OODA) model:
    
    1. THINK: Analyze the current state and goal
    2. PLAN: Decide what action to take next
    3. ACT: Execute the action (via LLM or tools)
    4. OBSERVE: Check the result
    5. ADAPT: Update plan if needed, or finish
    
    Safety guardrails prevent harmful actions while allowing
    the agent to operate autonomously on beneficial tasks.
    
    Usage:
        agent = AutonomousAgent()
        result = agent.run("Book me a flight to Tokyo")
        print(result.final_output)
    """
    
    def __init__(
        self,
        max_iterations: int = MAX_ITERATIONS,
        safety_guard: Optional[SafetyGuard] = None
    ):
        """
        Initialize the autonomous agent.
        
        Args:
            max_iterations: Maximum steps before forcing stop
            safety_guard: Optional safety guard instance
        """
        self.max_iterations = max_iterations
        self.safety_guard = safety_guard or SafetyGuard()
        
        # Execution state
        self.goal: Optional[str] = None
        self.plan: List[str] = []
        self.executed_steps: List[AgentStep] = []
        self.current_context: List[Dict[str, str]] = []
        
        # Callbacks for real-time updates
        self.callbacks: List[callable] = []
    
    def add_callback(self, callback: callable):
        """Add a callback for real-time execution updates."""
        self.callbacks.append(callback)
    
    def _notify_callbacks(self, step: AgentStep):
        """Send step update to all callbacks."""
        for cb in self.callbacks:
            try:
                cb(step)
            except Exception as e:
                print(f"Callback error: {e}")
    
    def run(self, goal: str, user_confirmation_callback: Optional[callable] = None) -> AgentResult:
        """
        Run the autonomous agent to achieve the given goal.
        
        Args:
            goal: The high-level goal to achieve
            user_confirmation_callback: Optional async function to request user confirmation
        
        Returns:
            AgentResult with execution details
        """
        start_time = time.time()
        self.goal = goal
        self.executed_steps = []
        self.current_context = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": f"My goal: {goal}"}
        ]
        
        self._notify(AgentPhase.PLANNING, f"Starting autonomous agent for goal: {goal}")
        
        # Main execution loop
        for iteration in range(1, self.max_iterations + 1):
            step_start = time.time()
            
            # Phase 1: THINK - Analyze situation
            thought = self._think(goal)
            self._notify(AgentPhase.THINKING, thought)
            
            # Phase 2: PLAN - Decide next action
            action = self._plan_next_action(goal)
            
            if not action:
                # No action needed - goal might be complete
                step = AgentStep(
                    iteration=iteration,
                    phase=AgentPhase.COMPLETED,
                    thought="No more actions needed. Goal appears complete.",
                    duration_ms=(time.time() - step_start) * 1000
                )
                self.executed_steps.append(step)
                self._notify_callbacks(step)
                break
            
            # Phase 3: SAFETY CHECK
            safety_result = self.safety_guard.check_action(action)
            
            if not safety_result.approved:
                if safety_result.requires_confirmation and user_confirmation_callback:
                    # Request confirmation from user
                    confirmed = user_confirmation_callback(action)
                    if not confirmed:
                        step = AgentStep(
                            iteration=iteration,
                            phase=AgentPhase.BLOCKED,
                            thought=thought,
                            action=action,
                            safety_level=safety_result.level,
                            duration_ms=(time.time() - step_start) * 1000
                        )
                        self.executed_steps.append(step)
                        self._notify_callbacks(step)
                        continue
                else:
                    step = AgentStep(
                        iteration=iteration,
                        phase=AgentPhase.BLOCKED,
                        thought=thought,
                        action=action,
                        safety_level=safety_result.level,
                        result=safety_result.message,
                        duration_ms=(time.time() - step_start) * 1000
                    )
                    self.executed_steps.append(step)
                    self._notify_callbacks(step)
                    continue
            
            # Phase 4: ACT - Execute the action
            self._notify(AgentPhase.ACTING, action)
            result = self._act(action)
            
            # Phase 5: OBSERVE - Check what happened
            self._notify(AgentPhase.OBSERVING, result)
            
            # Record the step
            step = AgentStep(
                iteration=iteration,
                phase=AgentPhase.ACTING,
                thought=thought,
                action=action,
                result=result,
                safety_level=safety_result.level,
                duration_ms=(time.time() - step_start) * 1000
            )
            self.executed_steps.append(step)
            self._notify_callbacks(step)
            
            # Add to context
            self.current_context.append({"role": "user", "content": f"Action: {action}"})
            self.current_context.append({"role": "assistant", "content": f"Result: {result}"})
            
            # Phase 6: CHECK IF DONE
            if self._is_goal_achieved(goal, result):
                self._notify(AgentPhase.COMPLETED, "Goal appears to be achieved!")
                break
        
        # Determine stop reason
        iterations = len(self.executed_steps)
        if iterations >= self.max_iterations:
            stop_reason = f"Reached maximum iterations ({self.max_iterations})"
        elif self.executed_steps and self.executed_steps[-1].phase == AgentPhase.COMPLETED:
            stop_reason = "Goal achieved"
        else:
            stop_reason = "Execution ended"
        
        return AgentResult(
            success=self.executed_steps[-1].phase == AgentPhase.COMPLETED if self.executed_steps else False,
            goal=goal,
            steps=self.executed_steps,
            final_output=self.executed_steps[-1].result if self.executed_steps else None,
            total_duration_ms=(time.time() - start_time) * 1000,
            iterations=iterations,
            stop_reason=stop_reason
        )
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the agent's reasoning."""
        return """You are an autonomous AI agent helping achieve user goals.

Your task is to break down the user's goal into specific, actionable steps.
For each step, think about:
1. What specific action needs to be taken
2. Whether it's safe and appropriate
3. What information you need

When responding, provide:
- Your thought process (THINK)
- The next specific action to take (ACTION)
- If the goal is complete, say DONE

Be thorough but concise. Prioritize safe, helpful actions.
If you need more information, take an action to gather it.
If the goal is unclear, ask for clarification."""

    def _think(self, goal: str) -> str:
        """
        THINK phase: Analyze the current situation.
        
        Args:
            goal: The user's goal
        
        Returns:
            The agent's thought process
        """
        if not client:
            return f"Analyzing goal: {goal}. Planning next action..."
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an autonomous agent thinking through a goal. Provide a brief analysis of the current situation."},
                    {"role": "user", "content": f"Goal: {goal}\n\nWhat's the current situation and what should I consider?"}
                ],
                max_tokens=200,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Thinking... (error: {e})"
    
    def _plan_next_action(self, goal: str) -> Optional[str]:
        """
        PLAN phase: Decide what action to take next.
        
        Args:
            goal: The user's goal
        
        Returns:
            The next action to take, or None if goal is complete
        """
        if not client:
            # Demo mode - simple action planning
            steps_so_far = len([s for s in self.executed_steps if s.action])
            if steps_so_far < 3:
                return f"Perform research on: {goal}"
            return None  # Demo completes after 3 steps
        
        try:
            # Build context of what's been done
            context = "\n".join([
                f"Step {i+1}: {s.action} -> {s.result}"
                for i, s in enumerate(self.executed_steps)
                if s.action
            ])
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an autonomous agent planner. Based on the goal and what's been done, decide the next specific action or say DONE if the goal is achieved."},
                    {"role": "user", "content": f"""Goal: {goal}

What has been done so far:
{context or "Nothing yet"}

What should I do next? Provide ONE specific action, or say DONE if the goal is complete."""}
                ],
                max_tokens=100,
                temperature=0.7
            )
            
            action = response.choices[0].message.content.strip()
            
            if "done" in action.lower() and len(action) < 20:
                return None
            
            return action
        except Exception as e:
            return f"Error planning: {e}"
    
    def _act(self, action: str) -> str:
        """
        ACT phase: Execute the planned action.
        
        In a full implementation, this would call actual tools or APIs.
        Here we simulate the action via the LLM.
        
        Args:
            action: The action to execute
        
        Returns:
            The result of the action
        """
        if not client:
            # Demo mode - simulated results
            return f"Executed: {action[:50]}... (Result: Action completed successfully)"
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are executing an action for an autonomous agent. Describe the result of this action as if you performed it. Be specific about outcomes."},
                    {"role": "user", "content": f"Execute this action and describe the result:\n\n{action}"}
                ],
                max_tokens=200,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error executing action: {e}"
    
    def _is_goal_achieved(self, goal: str, last_result: str) -> bool:
        """
        OBSERVE/ADAPT phase: Check if the goal is achieved.
        
        Args:
            goal: The original goal
            last_result: The result of the last action
        
        Returns:
            True if goal appears to be achieved
        """
        if not client:
            # Demo mode - complete after 3 action steps
            actions_taken = len([s for s in self.executed_steps if s.action])
            return actions_taken >= 3
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are evaluating whether a goal has been achieved. Answer YES or NO."},
                    {"role": "user", "content": f"Goal: {goal}\n\nLatest result: {last_result}\n\nHas the goal been achieved? (YES or NO)"}
                ],
                max_tokens=10,
                temperature=0
            )
            answer = response.choices[0].message.content.strip().upper()
            return "YES" in answer
        except Exception:
            return False
    
    def _notify(self, phase: AgentPhase, message: str):
        """Send a notification about the current phase."""
        step = AgentStep(
            iteration=len(self.executed_steps) + 1,
            phase=phase,
            thought=message,
            duration_ms=0
        )
        self._notify_callbacks(step)


# ============================================
# Demo and Interactive Mode
# ============================================

def demo_autonomous_agent():
    """Demonstrate the autonomous agent with a sample goal."""
    print("=" * 70)
    print("🤖 Autonomous Decision Agent - Chapter 10 Demo")
    print("=" * 70)
    print()
    
    agent = AutonomousAgent(max_iterations=5)
    
    # Track execution
    steps_displayed = []
    
    def progress_callback(step: AgentStep):
        icons = {
            AgentPhase.THINKING: "🤔",
            AgentPhase.PLANNING: "📋",
            AgentPhase.ACTING: "⚡",
            AgentPhase.OBSERVING: "👁️",
            AgentPhase.ADAPTING: "🔄",
            AgentPhase.COMPLETED: "✅",
            AgentPhase.BLOCKED: "🚫",
            AgentPhase.FAILED: "❌",
        }
        
        icon = icons.get(step.phase, "📝")
        
        if step.action:
            print(f"  {icon} [{step.phase.value.upper()}] {step.action[:60]}...")
            if step.result:
                print(f"     → {step.result[:80]}...")
        else:
            print(f"  {icon} [{step.phase.value.upper()}] {step.thought[:60]}...")
    
    agent.add_callback(progress_callback)
    
    # Run with a sample goal
    goal = "Research the latest developments in AI agents and summarize the key findings"
    
    print(f"🎯 Goal: {goal}")
    print("-" * 70)
    print("\nExecuting autonomous agent...\n")
    
    result = agent.run(goal)
    
    print("\n" + "-" * 70)
    print(f"\n📊 Execution Summary:")
    print(f"   Success: {'✅ Yes' if result.success else '❌ No'}")
    print(f"   Iterations: {result.iterations}")
    print(f"   Duration: {result.total_duration_ms:.0f}ms")
    print(f"   Stop Reason: {result.stop_reason}")
    
    if result.final_output:
        print(f"\n📦 Final Output:")
        print(f"   {result.final_output[:200]}...")


def interactive_autonomous_agent():
    """Run an interactive autonomous agent session."""
    print("\n" + "=" * 70)
    print("💬 Interactive Autonomous Agent")
    print("=" * 70)
    print()
    print("Give me a complex task and I'll autonomously work to achieve it!")
    print("I'll show you my thinking process as I break down and execute the task.")
    print("Type 'quit' to exit.\n")
    
    agent = AutonomousAgent(max_iterations=8)
    
    def progress_callback(step: AgentStep):
        icons = {
            AgentPhase.THINKING: "🤔 THINK",
            AgentPhase.PLANNING: "📋 PLAN",
            AgentPhase.ACTING: "⚡ ACT",
            AgentPhase.OBSERVING: "👁️ OBSERVE",
            AgentPhase.ADAPTING: "🔄 ADAPT",
            AgentPhase.COMPLETED: "✅ DONE",
            AgentPhase.BLOCKED: "🚫 BLOCKED",
            AgentPhase.FAILED: "❌ FAILED",
        }
        
        icon = icons.get(step.phase, "📝")
        
        if step.action:
            print(f"\n{icon}: {step.action[:70]}")
            if step.result:
                print(f"   Result: {step.result[:80]}...")
        else:
            print(f"\n{icon}: {step.thought[:70]}")
    
    agent.add_callback(progress_callback)
    
    while True:
        print("\n" + "=" * 70)
        goal = input("\n🎯 Enter your goal: ").strip()
        
        if goal.lower() in ["quit", "exit", "q"]:
            print("\nGoodbye! 👋")
            break
        
        if not goal:
            continue
        
        print("\n" + "-" * 70)
        print("Starting autonomous execution...\n")
        
        result = agent.run(goal)
        
        print("\n" + "-" * 70)
        print(f"\n✅ Completed in {result.iterations} iterations")
        print(f"   Stop reason: {result.stop_reason}")


# ============================================
# autonomous_agent - The main function for this chapter
# ============================================

def autonomous_agent(task: str) -> str:
    """
    Autonomous Decision Agent - makes decisions and acts autonomously.
    Implements Think-Act-Observe loop with planning phase.
    
    Args:
        task: Goal/task for autonomous completion
    
    Returns:
        Final result after autonomous execution
    """
    print(f"🎯 Starting autonomous agent for: {task}", flush=True)
    
    agent = AutonomousAgent()
    
    result = agent.run(task)
    
    return f"""✅ Autonomous agent completed in {result.iterations} iterations
Stop reason: {result.stop_reason}

Final output:
{result.final_output}"""


# ============================================
# Run the Agent
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        result = autonomous_agent(task)
        print(result)
    else:
        print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║     🤖 Chapter 10: Autonomous Decision Agent                   ║
║                                                               ║
║     The most sophisticated agent type!                         ║
║     Capable of:                                                ║
║     • Goal decomposition                                       ║
║     • Autonomous decision-making                              ║
║     • Multi-step execution with feedback                      ║
║     • Safety guardrails                                       ║
║                                                               ║
║     🏆 You've completed all 10 chapters!                       ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)
        
        # Run demo
        demo_autonomous_agent()
        
        # Interactive mode
        print("\n" + "="*70)
        response = input("\nRun interactive mode? (y/n): ").strip().lower()
        if response == 'y':
            interactive_autonomous_agent()
