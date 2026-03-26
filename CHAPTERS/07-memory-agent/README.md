# Chapter 7: Memory-Augmented Agent

> **Difficulty:** ⭐⭐⭐ Advanced  
> **Status:** ✅ Ready (Bug Fixed)  
> **Time to Complete:** ~45 minutes  

## 🎯 Overview

In this chapter, you'll build a **Memory-Augmented Agent** — an AI system that can remember previous conversations and retrieve relevant memories when needed. Unlike stateless Q&A bots that treat each query independently, a memory-augmented agent maintains context over time, learning from past interactions and using that knowledge to inform future responses.

This is the foundation of truly useful AI assistants like ChatGPT with memory, Claude with contextual memories, and personal AI agents that learn your preferences over time.

## 🧠 What You'll Learn

- What vector embeddings are and how they capture semantic meaning
- How semantic search works using cosine similarity
- Building a simple in-memory vector store
- Integrating memory retrieval into an agent's context window
- Memory management strategies (sliding window, importance weighting)
- Production considerations for vector databases

---

## 📚 Theory Section: How Memory Works in AI Agents

### The Problem: LLMs Are Stateless

Every time you call the OpenAI API (or any LLM API), the model processes your messages from scratch. It has no inherent memory of previous conversations unless you explicitly include that history in each request.

```python
# ❌ Without memory: Each request is stateless
response = openai.ChatCompletion.create(
    messages=[{"role": "user", "content": "My name is Alice"}]
)
# Model has no memory of this interaction

response = openai.ChatCompletion.create(
    messages=[{"role": "user", "content": "What is my name?"}]
)
# Model doesn't know! You'd have to ask it to include the previous messages.
```

### The Naive Solution: Full Conversation History

Include all previous messages in each request:

```python
messages = [
    {"role": "user", "content": "My name is Alice"},
    {"role": "assistant", "content": "Nice to meet you, Alice!"},
    {"role": "user", "content": "What is my name?"}
]

response = openai.ChatCompletion.create(messages=messages)
# ✅ Model knows the name because it's in the messages
```

**Problems with this approach:**
1. **Context window limits** — GPT-4 has 8K-128K tokens max. What if you have 10,000 messages?
2. **Cost** — You're paying for all those tokens on every request
3. **Latency** — More tokens = slower generation
4. **Noise** — Most of that history isn't relevant to the current question

### The Smart Solution: Semantic Memory

Instead of remembering *everything* and retrieving *everything*, we can:

1. **Store memories as embeddings** — Convert each piece of information into a vector
2. **Retrieve relevant memories** — When a new question comes in, find the most *similar* memories using cosine similarity
3. **Include only relevant memories** — Add just the top-K most relevant memories to the context

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Memory-Augmented Agent                            │
│                                                                      │
│  User: "What's my name again?"                                       │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 1: Embed the Query                                         │  │
│  │                                                                  │  │
│  │  "What's my name again?" → [0.2, -0.1, 0.8, ...] (1536-dim)   │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 2: Search Vector Store                                     │  │
│  │                                                                  │  │
│  │  memories = [                                                   │  │
│  │    {"text": "User said: My name is Alice", embedding: [...]},   │  │
│  │    {"text": "Assistant: Nice to meet you!", embedding: [...]},  │  │
│  │    {"text": "Weather is sunny today", embedding: [...]}        │  │
│  │  ]                                                              │  │
│  │                                                                  │  │
│  │  cosine_similarity(query_embedding, memory_embeddings)          │  │
│  │  → "My name is Alice" has HIGH similarity                       │  │
│  │  → "Weather is sunny" has LOW similarity                        │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 3: Retrieve Top-K Relevant Memories                       │  │
│  │                                                                  │  │
│  │  relevant_memories = ["My name is Alice", "Nice to meet you"]   │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Step 4: Include in Context                                      │  │
│  │                                                                  │  │
│  │  system: "You are a helpful assistant. Relevant memories:\n"     │  │
│  │          "My name is Alice"                                     │  │
│  │  user: "What's my name?"                                        │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  Assistant: "Your name is Alice!"                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### What Are Embeddings?

An **embedding** is a numerical representation of text where similar texts have similar vectors. OpenAI's `text-embedding-ada-002` produces 1,536 numbers for any text input:

```
"Hello, how are you?" → [0.002, -0.031, 0.028, 0.001, ..., -0.012]  (1536 numbers)

"What's your name?"  → [0.003, -0.029, 0.025, 0.008, ..., -0.015]  (similar direction!)

"The weather is nice"→ [-0.041, 0.089, -0.033, 0.051, ..., 0.023]  (different direction!)
```

**Key insight:** The *angle* between vectors captures *meaning*. Two vectors pointing in similar directions have high cosine similarity, even if they're completely different words.

### Cosine Similarity

Cosine similarity measures how similar two vectors are by computing the cosine of the angle between them:

```
cosine_similarity(A, B) = (A · B) / (||A|| × ||B||)
```

| Value | Meaning |
|-------|---------|
| **1.0** | Identical direction (perfect match) |
| **0.5** | Somewhat similar |
| **0.0** | Orthogonal (unrelated) |
| **-1.0** | Opposite direction (antonym-like) |

### The SimpleVectorStore Implementation

```python
class SimpleVectorStore:
    def __init__(self, max_memories: int = 100):
        self.memories = []  # List of {"text": str, "embedding": list}
        self.max_memories = max_memories
    
    def add(self, text: str):
        """Store a memory with its embedding."""
        embedding = get_embedding(text)  # Call OpenAI API
        self.memories.append({
            "text": text,
            "embedding": embedding,
            "timestamp": datetime.now().isoformat()
        })
        
        # Evict old memories if over limit
        if len(self.memories) > self.max_memories:
            self.memories = self.memories[-self.max_memories:]
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Find the most similar memories to the query."""
        if not self.memories:
            return []
        
        # Embed the query
        query_embedding = get_embedding(query)
        
        # Score each memory by cosine similarity
        scored = []
        for memory in self.memories:
            score = cosine_similarity(query_embedding, memory["embedding"])
            scored.append((score, memory))
        
        # Sort by score descending, return top K
        scored.sort(key=lambda x: x[0], reverse=True)
        return [mem for score, mem in scored[:top_k]]
```

### Why Not Just Use Keyword Search?

Keyword search (e.g., "find memories containing 'Alice'") fails when:
- The user asks "What did I tell you about myself?" — no keywords
- The relevant memory uses synonyms ("told you my name" vs "my name is")
- The memory is paraphrased ("I'm 30 years old" vs "I celebrated my 30th birthday last week")

**Semantic search with embeddings** finds conceptually related content even when exact words differ.

---

## 📖 The Code Explained (Line-by-Line)

### 1. Cosine Similarity Function

```python
def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculate cosine similarity between two vectors.
    
    cosine_similarity(A, B) = dot(A, B) / (||A|| * ||B||)
    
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
            return 0.0  # Zero vector has no direction
        return np.dot(v1, v2) / (norm1 * norm2)
    
    # Fallback pure Python implementation
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return dot_product / (magnitude1 * magnitude2)
```

**Key insight:** We check for zero vectors before dividing. A zero vector has no direction, so its similarity with any other vector should be 0 (not an error from dividing by zero).

### 2. Get Embedding Function

```python
def get_embedding(text: str) -> List[float]:
    """
    Convert text to an embedding vector using OpenAI's API.
    
    Returns:
        A 1536-dimensional vector representing the text
    """
    if not client:
        # Return a mock embedding for demo mode
        return [0.0] * 1536
    
    try:
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error getting embedding: {e}")
        return [0.0] * 1536
```

**Note:** In demo mode (no API key), we return a zero vector. Cosine similarity between zero vectors returns 0 (handled by our zero-check fix).

### 3. Vector Store Search

```python
def search(self, query: str, top_k: int = 5) -> List[Dict]:
    """Find the most semantically similar memories to the query."""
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
```

### 4. Memory-Augmented Chat

```python
class MemoryAgent:
    def __init__(self, system_prompt: str = None):
        self.memory = SimpleVectorStore()
        self.system_prompt = system_prompt or """You are a helpful AI assistant with memory."""
        self.conversation_history = []
    
    def chat(self, user_message: str) -> str:
        # 1. Store user message in memory
        self.memory.add(f"User said: {user_message}")
        
        # 2. Retrieve relevant memories
        relevant_context = self.memory.get_context(user_message)
        
        # 3. Build prompt with system + memories + history + user
        messages = [
            {"role": "system", "content": f"{self.system_prompt}\n\nRelevant memories:\n{relevant_context}"}
        ]
        
        # 4. Add recent conversation history (last 10 turns)
        for msg in self.conversation_history[-10:]:
            messages.append(msg)
        
        messages.append({"role": "user", "content": user_message})
        
        # 5. Call LLM (or demo response)
        if not client:
            response = self._demo_response(user_message, relevant_context)
        else:
            response_obj = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            response = response_obj.choices[0].message.content
        
        # 6. Store assistant response in memory
        self.memory.add(f"Assistant said: {response}")
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response
```

---

## 🔧 Key Concepts

### Embedding Model Comparison

| Model | Dimensions | Cost | Speed | Quality |
|-------|------------|------|-------|---------|
| **text-embedding-ada-002** | 1536 | $0.10/1M tokens | Fast | Good |
| **text-embedding-3-small** | 1536 | $0.02/1M tokens | Very fast | Good |
| **text-embedding-3-large** | 3072 | $0.13/1M tokens | Fast | Better |

### Memory Management Strategies

```python
# Strategy 1: Sliding Window (FIFO)
# Keep only the N most recent memories
if len(self.memories) > self.max_memories:
    self.memories = self.memories[-self.max_memories:]

# Strategy 2: Importance Weighting
# Memories mentioned multiple times are more important
memory.importance_score = count_occurrences(memory.text)

# Strategy 3: Summarization
# Compress old memories into summaries
def summarize_old_memories(memories, target_count=50):
    # Group related memories
    # Summarize each group
    # Keep only the summaries
    pass

# Strategy 4: Topic Clustering
# Cluster memories by semantic similarity
# Keep one representative per cluster
```

### Vector Store vs. Full-Text Search

| Aspect | Vector Store | Full-Text Search |
|--------|-------------|------------------|
| **Matches** | Semantic meaning | Exact keywords |
| **Synonyms** | ✅ Yes | ❌ No |
| **Paraphrases** | ✅ Yes | ❌ No |
| **Speed** | O(n) but fast with indexes | O(n) or O(log n) |
| **Storage** | Larger (embeddings) | Smaller |
| **Cost** | Embedding API calls | Indexing only |

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai numpy
```

### 2. Set Your API Key

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Memory Agent

```bash
python code.py
```

### 4. Try It Out

```
🤖 Memory-Augmented Agent - Chapter 7 Demo
===========================================

You: My name is Alice
🤖: Nice to meet you, Alice!

You: What is my name?
🤖: Your name is Alice! I remember you told me earlier.

You: I work at Google as a software engineer
🤖: That's great! So you're Alice, a software engineer at Google.

You: What's my job?
🤖: You're a software engineer at Google!
```

---

## 🎯 Exercises

### Exercise 1: Add Memory Persistence (Easy)
**Goal:** Save memories to a file so they persist across sessions.

```python
def save_memories(self, filepath: str):
    """Save memories to a JSON file."""
    with open(filepath, 'w') as f:
        json.dump(self.memories, f)

def load_memories(self, filepath: str):
    """Load memories from a JSON file."""
    with open(filepath, 'r') as f:
        self.memories = json.load(f)
```

### Exercise 2: Add Memory Importance Scoring (Medium)
**Goal:** Track which memories are accessed most often and prioritize them.

```python
def remember(self, text: str):
    """Add memory with importance tracking."""
    memory = {
        "text": text,
        "embedding": get_embedding(text),
        "access_count": 0,
        "last_accessed": datetime.now().isoformat()
    }

def search_with_importance(self, query, top_k=5):
    """Search with a combined score of relevance + importance."""
    # Similarity + (access_count * importance_weight)
    pass
```

### Exercise 3: Add Memory Tags/Categories (Medium)
**Goal:** Organize memories by category (personal, work, facts, preferences).

```python
def add_tagged_memory(self, text: str, tag: str):
    """Add memory with a category tag."""
    memory = {
        "text": text,
        "embedding": get_embedding(text),
        "tag": tag  # e.g., "personal", "work", "preference"
    }

def retrieve_by_tag(self, tag: str) -> List[Dict]:
    """Get all memories with a specific tag."""
    return [m for m in self.memories if m.get("tag") == tag]
```

### Exercise 4: Implement Memory Summarization (Hard)
**Goal:** When memories exceed a limit, summarize old ones.

```python
def auto_summarize(self, max_memories: int = 100):
    """Summarize old memories when exceeding limit."""
    if len(self.memories) <= max_memories:
        return
    
    # Get memories to summarize
    old_memories = self.memories[:-max_memories]
    
    # Use LLM to summarize them
    summary_text = summarize_with_llm(old_memories)
    
    # Replace old memories with a single summarized memory
    self.memories = self.memories[-max_memories:]
    self.add(f"Past context summary: {summary_text}")
```

### Exercise 5: Build a "Forget" Mechanism (Hard)
**Goal:** Allow the agent to decide what to remember/forget.

```python
def should_remember(self, text: str) -> bool:
    """Use LLM to decide if this memory is worth keeping."""
    response = openai.chat.completions.create(
        messages=[{
            "role": "user",
            "content": f"Should I remember this? Reply YES or NO.\n\n'{text}'"
        }]
    )
    return "YES" in response.choices[0].message.content.upper()
```

---

## 🔧 Troubleshooting Guide

### Problem: "NaN" or invalid similarity scores

**Cause:** Cosine similarity divided by zero (zero vectors in demo mode).

**Fixes:**
1. ✅ This was a bug — now fixed in the code
2. If using your own embedding model, ensure it never returns all-zero vectors
3. Check if `np.linalg.norm(vec)` returns 0 before dividing

### Problem: Memory retrieval returns irrelevant results

**Cause:** Embeddings don't capture what you need.

**Fixes:**
1. Rephrase memories to be more descriptive
2. Include context in memories: "User's name is Alice" instead of "Alice"
3. Increase `top_k` to retrieve more candidates

### Problem: Memory grows unbounded

**Cause:** No limit on how many memories can be stored.

**Fixes:**
1. Implement sliding window (delete old memories)
2. Implement summarization of old memories
3. Add importance-based eviction

### Problem: "OpenAI API error" when getting embeddings

**Cause:** API key issue or rate limiting.

**Fixes:**
1. Check `OPENAI_API_KEY` environment variable
2. Add retry logic with exponential backoff
3. Use a local embedding model (e.g., sentence-transformers) for offline use

### Problem: Memory doesn't work across sessions

**Cause:** Memories are stored in memory only (RAM).

**Fixes:**
1. Save to disk (JSON, SQLite, etc.)
2. Use a vector database (ChromaDB, Pinecone)
3. Implement auto-save on every `add()` operation

---

## 💡 Extension Ideas

### 1. Hybrid Search
Combine vector similarity with keyword matching:

```python
def hybrid_search(self, query, top_k=5):
    """Combine semantic and keyword search."""
    semantic_results = self.search(query, top_k * 2)
    keyword_results = self.keyword_search(query, top_k * 2)
    
    # Combine with weighted scoring
    combined = merge_results(semantic_results, keyword_results)
    return combined[:top_k]
```

### 2. Memory Graphs
Store relationships between memories:

```python
class KnowledgeGraphMemory:
    """Memories connected by relationships."""
    def add(self, subject, relation, object):
        # "Alice" -- works_at --> "Google"
        # "Google" -- located_in --> "Mountain View"
        pass
```

### 3. Embedding Caching
Don't re-embed the same text twice:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_embedding_cached(text: str) -> Tuple[float, ...]:
    """Cache embeddings to avoid redundant API calls."""
    return tuple(get_embedding(text))
```

### 4. Persistent Vector Database
Use ChromaDB for production-scale memory:

```python
import chromadb

client = chromadb.Client()
collection = client.create_collection("memories")

def add_memory(collection, text, metadata):
    embedding = get_embedding(text)
    collection.add(
        embeddings=[embedding],
        documents=[text],
        metadatas=[metadata]
    )
```

### 5. Memory Versioning
Track how memories evolve over time:

```python
def update_memory(self, memory_id: str, new_text: str):
    """Update a memory and keep the old version."""
    old_memory = self.get_memory(memory_id)
    self.add_history({
        "id": memory_id,
        "old_text": old_memory["text"],
        "new_text": new_text,
        "timestamp": datetime.now().isoformat()
    })
```

---

## 🌍 Real-World Use Cases

### 1. Personal AI Assistants
Apps like Rewind.ai and Limitless:
- Remember everything you've said, viewed, or done
- Answer questions about your past conversations
- "What was that article I read about AI last week?"

### 2. Customer Support Agents
With memory, support bots can:
- Remember previous support tickets
- Know the customer's history without asking
- Provide personalized support over long conversations

### 3. Healthcare AI
Memory enables:
- Tracking patient history across sessions
- Remembering medication changes
- Maintaining context over long treatment timelines

### 4. Educational Tutors
AI tutors with memory can:
- Track what topics a student has mastered
- Remember a student's learning style
- Pick up where previous sessions left off

### 5. Autonomous Agents
Agents like AutoGPT and BabyAGI use memory to:
- Remember goals and sub-goals
- Track completed and pending tasks
- Learn from previous failed attempts

---

## 📚 Further Reading

- [OpenAI Embeddings Documentation](https://platform.openai.com/docs/guides/embeddings) — Official embedding guide
- [ChromaDB](https://docs.trychroma.com/) — Open-source vector database
- [Pinecone](https://www.pinecone.io/) — Managed vector database
- [Sentence-Transformers](https://www.sbert.net/) — Open-source embedding models
- [Cosine Similarity Explained](https://en.wikipedia.org/wiki/Cosine_similarity) — Mathematical foundation
- [RAG (Retrieval-Augmented Generation)](https://arxiv.org/abs/2005.11401) — Combining memory with LLM generation

---

## 🚢 Next Steps

Now that your agent has memory, consider adding:

1. **Workflow automation** — Chain memory with other tools (Ch08)
2. **Conversational interface** — Natural dialogue with memory (Ch09)
3. **Autonomous agents** — Self-directed agents with memory (Ch10)
4. **Multi-modal** — Remember image analyses (Ch06)
5. **Research** — Remember research findings (Ch05)

---

**[← Back to Main README](../README.md) | [Chapter 8: Workflow Automation Agent →](../08-workflow-agent/)**

**[← Previous Chapter](../06-multimodal-agent/README.md) | [Next Chapter →](../08-workflow-agent/README.md)**
