"""
Chapter 7: Memory-Augmented Agent
===================================

An AI agent that can remember previous conversations and retrieve
relevant memories when needed.

This agent uses OpenAI's embedding API to convert text into
numerical vectors (embeddings), then stores these vectors in a
simple in-memory store. When asked something, it retrieves the
most semantically similar memories to include in the context.

What you'll learn:
- How text embeddings capture semantic meaning
- How to build a simple vector store
- Cosine similarity for finding related content
- Integrating memory retrieval into agent context

Usage:
    python code.py

Requirements:
    pip install openai numpy

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key
"""

import os
import json
import math
from datetime import datetime
from typing import List, Dict, Optional

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI SDK not installed. Install with: pip install openai")

# Try to import numpy for cosine similarity
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("Warning: NumPy not installed. Using fallback similarity calculation.")

# ============================================
# Configuration
# ============================================

API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")

if OPENAI_AVAILABLE and API_KEY != "YOUR_API_KEY_HERE":
    client = OpenAI(api_key=API_KEY)
else:
    client = None

# Embedding model - ada-002 is recommended for most use cases
# It's fast, cheap, and high quality
EMBEDDING_MODEL = "text-embedding-ada-002"

# Maximum number of memories to store (prevents unlimited growth)
MAX_MEMORIES = 100

# Number of memories to retrieve for context
RETRIEVAL_TOP_K = 5


# ============================================
# Embedding Functions
# ============================================

def get_embedding(text: str) -> List[float]:
    """
    Convert text to an embedding vector using OpenAI's API.
    
    Embeddings are numerical representations of text where similar
    texts have similar vectors. This allows us to find related
    content by measuring vector similarity.
    
    Args:
        text: The text to embed (max ~8000 tokens)
    
    Returns:
        A list of floats representing the text's embedding vector
    """
    if not client:
        # Return a mock embedding for demo mode
        # In production, always use real embeddings
        return [0.0] * 1536
    
    try:
        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error getting embedding: {e}")
        return [0.0] * 1536


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculate cosine similarity between two vectors.
    
    Cosine similarity measures how similar two vectors are based on
    the angle between them, ignoring magnitude. Value ranges from -1
    (opposite) to 1 (identical), with 0 meaning orthogonal (unrelated).
    
    Args:
        vec1: First embedding vector
        vec2: Second embedding vector
    
    Returns:
        Float between -1 and 1 representing similarity
    """
    if NUMPY_AVAILABLE:
        # Use numpy for efficient computation
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        if norm1 == 0 or norm2 == 0:
            return 0.0  # Zero vector has no direction, similarity is 0
        return np.dot(v1, v2) / (norm1 * norm2)
    
    # Fallback pure Python implementation
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return dot_product / (magnitude1 * magnitude2)


# ============================================
# Simple Vector Store
# ============================================

class SimpleVectorStore:
    """
    A simple in-memory vector store for embeddings.
    
    This is NOT production-ready (use ChromaDB, Pinecone, etc. for that)
    but demonstrates the core concepts of vector storage and retrieval.
    
    Features:
    - Store text + embedding pairs
    - Search by semantic similarity
    - Automatic memory limit with FIFO eviction
    """
    
    def __init__(self, max_memories: int = MAX_MEMORIES):
        """
        Initialize the vector store.
        
        Args:
            max_memories: Maximum number of memories to store.
                         When exceeded, oldest memories are removed.
        """
        self.memories: List[Dict] = []
        self.max_memories = max_memories
    
    def add(self, text: str, metadata: Optional[Dict] = None) -> None:
        """
        Add a new memory to the store.
        
        Automatically generates the embedding for the text and
        stores it alongside the text and optional metadata.
        
        Args:
            text: The text content to remember
            metadata: Optional additional data (timestamp, category, etc.)
        """
        embedding = get_embedding(text)
        
        memory = {
            "text": text,
            "embedding": embedding,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        
        self.memories.append(memory)
        
        # Enforce memory limit by removing oldest memories
        if len(self.memories) > self.max_memories:
            self.memories = self.memories[-self.max_memories:]
    
    def search(self, query: str, top_k: int = RETRIEVAL_TOP_K) -> List[Dict]:
        """
        Find the most semantically similar memories to the query.
        
        1. Embeds the query text
        2. Compares against all stored memories using cosine similarity
        3. Returns the top_k most similar memories
        
        Args:
            query: The search query text
            top_k: Number of results to return
        
        Returns:
            List of memory dictionaries, sorted by relevance
        """
        if not self.memories:
            return []
        
        # Embed the query
        query_embedding = get_embedding(query)
        
        # Calculate similarity to each memory
        scored_memories = []
        for memory in self.memories:
            similarity = cosine_similarity(query_embedding, memory["embedding"])
            scored_memories.append((similarity, memory))
        
        # Sort by similarity (descending) and take top_k
        scored_memories.sort(key=lambda x: x[0], reverse=True)
        
        return [memory for _, memory in scored_memories[:top_k]]
    
    def get_context(self, query: str, top_k: int = RETRIEVAL_TOP_K) -> str:
        """
        Get a formatted context string from relevant memories.
        
        Useful for directly inserting into a prompt as context.
        
        Args:
            query: The search query
            top_k: Number of memories to retrieve
        
        Returns:
            Formatted string with relevant memories
        """
        memories = self.search(query, top_k)
        
        if not memories:
            return "No relevant memories found."
        
        context_parts = []
        for i, memory in enumerate(memories, 1):
            context_parts.append(f"[Memory {i}]: {memory['text']}")
        
        return "\n".join(context_parts)
    
    def clear(self) -> None:
        """Remove all memories from the store."""
        self.memories = []
    
    def count(self) -> int:
        """Return the number of stored memories."""
        return len(self.memories)


# ============================================
# Memory-Augmented Agent
# ============================================

class MemoryAgent:
    """
    An AI agent with memory capabilities.
    
    This agent:
    1. Stores all conversation turns in memory
    2. When responding, retrieves relevant memories for context
    3. Includes retrieved memories in the prompt sent to the LLM
    
    This allows the agent to "remember" facts from earlier in the
    conversation, even after many other messages.
    """
    
    def __init__(self, system_prompt: Optional[str] = None):
        """
        Initialize the memory agent.
        
        Args:
            system_prompt: Optional custom system prompt.
                          If not provided, uses a default helpful assistant prompt.
        """
        self.memory = SimpleVectorStore()
        
        # Default system prompt that instructs the agent to use memory context
        self.system_prompt = system_prompt or """You are a helpful AI assistant with memory.

When the user provides context from previous memories, use that information
to provide personalized, context-aware responses. If you don't have
relevant memories, just answer based on general knowledge."""
        
        # Conversation history (separate from semantic memory)
        # This is ordered context, not semantic retrieval
        self.conversation_history: List[Dict[str, str]] = []
    
    def chat(self, user_message: str) -> str:
        """
        Process a user message and return the agent's response.
        
        This method:
        1. Stores the user message in memory
        2. Retrieves relevant memories for context
        3. Builds a prompt with system + memories + history + user message
        4. Calls the LLM and returns the response
        5. Stores the assistant's response in memory too
        
        Args:
            user_message: The user's message
        
        Returns:
            The assistant's response as a string
        """
        # Store user message in memory
        self.memory.add(f"User said: {user_message}")
        
        # Retrieve relevant memories
        relevant_context = self.memory.get_context(user_message)
        
        # Build the full prompt
        messages = [
            {"role": "system", "content": f"{self.system_prompt}\n\nRelevant memories:\n{relevant_context}"}
        ]
        
        # Add recent conversation history (last 10 turns for context)
        history_limit = 10
        for msg in self.conversation_history[-history_limit:]:
            messages.append(msg)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        # If no API key, return demo response
        if not client:
            response = self._demo_response(user_message, relevant_context)
        else:
            # Call the LLM
            try:
                response_obj = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages,
                    max_tokens=500,
                    temperature=0.7
                )
                response = response_obj.choices[0].message.content
            except Exception as e:
                response = f"Error: {str(e)}"
        
        # Store assistant response in memory
        self.memory.add(f"Assistant said: {response}")
        
        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response
    
    def _demo_response(self, user_message: str, memory_context: str) -> str:
        """
        Generate demo responses when no API key is configured.
        """
        msg_lower = user_message.lower()
        
        # Check if user is asking about something remembered
        if "name" in msg_lower or "called" in msg_lower or "remember" in msg_lower:
            if "no relevant" not in memory_context.lower() and memory_context != "No relevant memories found.":
                # Extract info from memory
                return f"I do have memories of this conversation! You mentioned: '{memory_context}'. This is what I remember from earlier in our conversation."
            return "I don't have specific memories about that yet. Try telling me something and then ask me about it!"
        
        # User is providing information to remember
        if "my name" in msg_lower or "i am" in msg_lower or "i'm" in msg_lower:
            return "Got it! I'll remember that. Feel free to ask me later and I should be able to recall it."
        
        # Default response
        return f"I've received your message and stored it in memory. Memory has {self.memory.count()} items. Ask me questions that reference earlier parts of our conversation!"


# ============================================
# Global Agent Instance
# ============================================

# Create a global agent instance for demo purposes
agent = MemoryAgent()


# ============================================
# Interactive Chat Loop
# ============================================

def chat_loop():
    """
    Run an interactive chat loop demonstrating the memory agent.
    """
    print("=" * 60)
    print("🤖 Memory-Augmented Agent - Chapter 7 Demo")
    print("=" * 60)
    print()
    print("I'm an AI with memory! Tell me things and I'll remember them.")
    print("Try: 'My name is [your name]' then ask 'What is my name?'")
    print("Type 'memory' to see stored memories, 'clear' to reset.")
    print("Type 'quit' to exit.")
    print()
    
    if not client:
        print("⚠️  Running in demo mode (no API key)")
        print()
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        if user_input.lower() == 'memory':
            print(f"\n📝 Stored memories ({agent.memory.count()}):")
            for i, m in enumerate(agent.memory.memories[-5:], 1):
                print(f"  {i}. {m['text'][:80]}...")
            print()
            continue
        
        if user_input.lower() == 'clear':
            agent.memory.clear()
            agent.conversation_history.clear()
            print("\n🧹 Memory cleared!")
            continue
        
        if not user_input:
            continue
        
        response = agent.chat(user_input)
        print(f"\n🤖: {response}\n")


# ============================================
# memory_agent - The main function for this chapter
# ============================================

# Global memory store for persistence between calls
_memory_store = {"messages": [], "last_response": ""}

def memory_agent(message: str, history: List[Dict[str, str]] = None) -> str:
    """
    Memory-Augmented Agent - stores and retrieves conversation context.
    Uses a simple list for memory storage.
    
    Args:
        message: User's message
        history: Conversation history (sliding window)
    
    Returns:
        Agent response with memory context
    """
    global _memory_store
    
    if history is None:
        history = []
    
    # Add user message to memory store
    _memory_store["messages"].append({"role": "user", "content": message})
    
    # Build context from history
    context = "\n".join([f"{m['role']}: {m['content']}" for m in history[-5:]])
    
    # Create agent instance
    agent = MemoryAgent()
    
    # Add historical context if any
    for msg in history[-5:]:
        agent.conversation_history.append(msg)
    
    # Get response
    response = agent.chat(message)
    
    # Store assistant response
    _memory_store["messages"].append({"role": "assistant", "content": response})
    _memory_store["last_response"] = response
    
    return f"[Memory: {len(_memory_store['messages'])} messages stored]\n\n{response}"


# ============================================
# Run the Agent
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        result = memory_agent(message)
        print(result)
    else:
        chat_loop()
