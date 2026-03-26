"""
Build Your Own AI Agent - Flask Backend
========================================
This Flask application serves the landing page, chapter pages,
and provides API endpoints for the interactive demos.

API Endpoints:
- GET  /              : Landing page
- GET  /chapter/<id>  : Chapter page
- GET  /demo/<id>    : Demo page
- POST /api/chat/<id> : Chat with agent (demo)

Setup:
1. Install dependencies: pip install flask openai
2. Set your OpenAI API key (see below)
3. Run: python app.py
4. Open: http://localhost:5001
"""

import os
import json
import html
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS

# OpenAI SDK - for actual LLM calls
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI SDK not installed. Demo will return mock responses.")

# ============================================
# Configuration
# ============================================

# IMPORTANT: Replace with your actual OpenAI API key
# Get one at: https://platform.openai.com/api-keys
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', 'YOUR_API_KEY_HERE')

# Flask app setup
app = Flask(__name__,
            template_folder='.',
            static_folder='static')
CORS(app)

# Initialize OpenAI client (if available)
if OPENAI_AVAILABLE and OPENAI_API_KEY != 'YOUR_API_KEY_HERE':
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None
    print("Note: Running in demo mode. Set OPENAI_API_KEY for real responses.")

# ============================================
# Chapter Definitions
# ============================================

CHAPTERS = [
    {
        'id': '01',
        'slug': 'qa-bot',
        'title': 'Simple Q&A Bot',
        'subtitle': 'Build your first AI-powered chatbot with OpenAI',
        'difficulty': 1,
        'status': 'ready',
        'description': 'Start here! Learn the fundamentals of building an LLM-powered chatbot. We\'ll make a simple question-answering bot that responds to user queries using OpenAI\'s GPT model.',
        'key_concepts': [
            'Calling the OpenAI API',
            'Formatting messages for chat',
            'Handling user input and responses',
            'Basic error handling'
        ]
    },
    {
        'id': '02',
        'slug': 'tool-agent',
        'title': 'Tool-Using Agent',
        'subtitle': 'Give your AI agent superpowers with tools',
        'difficulty': 2,
        'status': 'coming-soon',
        'description': 'Learn how to equip your agent with tools like calculators, search engines, and APIs. The agent will intelligently choose when to use each tool.',
        'key_concepts': [
            'Defining tool schemas',
            'Tool execution loop',
            'Result parsing and utilization',
            'Multi-step reasoning'
        ]
    },
    {
        'id': '03',
        'slug': 'browser-agent',
        'title': 'Browser Automation Agent',
        'subtitle': 'Build an agent that browses the web',
        'difficulty': 3,
        'status': 'coming-soon',
        'description': 'Create an agent that can navigate websites, extract information, and interact with web pages just like a human user would.',
        'key_concepts': [
            'Web scraping fundamentals',
            'HTML parsing with BeautifulSoup',
            'Multi-step navigation',
            'Information extraction'
        ]
    },
    {
        'id': '04',
        'slug': 'coding-agent',
        'title': 'Coding Agent',
        'subtitle': 'An AI that writes and executes code',
        'difficulty': 4,
        'status': 'coming-soon',
        'description': 'Build an agent that can write, execute, and debug code. Perfect for automating programming tasks and building coding assistants.',
        'key_concepts': [
            'Code generation with LLMs',
            'Sandboxed code execution',
            'Error handling and retry logic',
            'Output parsing'
        ]
    },
    {
        'id': '05',
        'slug': 'research-agent',
        'title': 'Research Assistant Agent',
        'subtitle': 'Automate research with AI agents',
        'difficulty': 2,
        'status': 'coming-soon',
        'description': 'Create an agent that searches multiple sources, reads and summarizes content, and presents well-organized research reports.',
        'key_concepts': [
            'Multi-source search aggregation',
            'Content summarization',
            'Citation and reference formatting',
            'Research workflow automation'
        ]
    },
    {
        'id': '06',
        'slug': 'multimodal-agent',
        'title': 'Multi-Modal Agent',
        'subtitle': 'Process images, audio, and text together',
        'difficulty': 3,
        'status': 'ready',
        'description': 'Build an agent that can understand and respond to images, audio, and text simultaneously.',
        'key_concepts': [
            'Vision API integration',
            'Audio transcription',
            'Cross-modal reasoning',
            'Multi-modal output generation'
        ]
    },
    {
        'id': '07',
        'slug': 'memory-agent',
        'title': 'Memory-Augmented Agent',
        'subtitle': 'Give your agent long-term memory',
        'difficulty': 3,
        'status': 'ready',
        'description': 'Learn to implement persistent memory systems so your agent can remember past conversations and learn from them.',
        'key_concepts': [
            'Vector embeddings',
            'Semantic search',
            'Conversation history management',
            'Memory consolidation'
        ]
    },
    {
        'id': '08',
        'slug': 'workflow-agent',
        'title': 'Workflow Automation Agent',
        'subtitle': 'Orchestrate complex multi-step tasks',
        'difficulty': 4,
        'status': 'ready',
        'description': 'Build agents that can handle complex, multi-step workflows with branching logic and conditional execution.',
        'key_concepts': [
            'Workflow definition',
            'State management',
            'Conditional branching',
            'Task orchestration'
        ]
    },
    {
        'id': '09',
        'slug': 'conversational-agent',
        'title': 'Conversational Agent',
        'subtitle': 'Build engaging AI conversations',
        'difficulty': 2,
        'status': 'ready',
        'description': 'Create a polished conversational agent with personality, context awareness, and natural dialogue flow.',
        'key_concepts': [
            'Context window management',
            'Conversation flow design',
            'Personality and tone',
            'Turn-taking and coherence'
        ]
    },
    {
        'id': '10',
        'slug': 'autonomous-agent',
        'title': 'Autonomous Decision Agent',
        'subtitle': 'Build self-directed AI agents',
        'difficulty': 5,
        'status': 'ready',
        'description': 'The ultimate challenge: build an agent that can set goals, make decisions, and take actions autonomously to complete complex tasks.',
        'key_concepts': [
            'Goal decomposition',
            'Decision making frameworks',
            'Autonomous action execution',
            'Safety and constraint handling'
        ]
    }
]

# ============================================
# Routes - Pages
# ============================================

@app.route('/')
def index():
    """Landing page with all chapter listings"""
    return render_template('index.html', chapters=CHAPTERS)

@app.route('/chapter/<chapter_id>')
def chapter(chapter_id):
    """Individual chapter page"""
    chapter = next((c for c in CHAPTERS if c['id'] == chapter_id), None)
    if not chapter:
        return "Chapter not found", 404

    # Dynamically load the actual code.py for this chapter
    # Directory format is {id}-{slug}, e.g. "01-qa-bot"
    chapter_dir = f"{chapter['id']}-{chapter['slug']}"
    code_path = os.path.join('CHAPTERS', chapter_dir, 'code.py')
    try:
        with open(code_path, 'r') as f:
            code_content = f.read()
    except FileNotFoundError:
        code_content = f"# Code file not found: {code_path}"

    return render_template('chapter.html', chapter=chapter, chapters=CHAPTERS, code_content=code_content)

@app.route('/demo/<demo_id>')
def demo(demo_id):
    """Interactive demo page"""
    # Map demo IDs to chapter folders
    demo_map = {
        '1': '01-qa-bot',
        '01': '01-qa-bot',
        '2': '02-tool-agent',
        '02': '02-tool-agent',
        '3': '03-browser-agent',
        '03': '03-browser-agent',
        '4': '04-coding-agent',
        '04': '04-coding-agent',
        '5': '05-research-agent',
        '05': '05-research-agent',
        '6': '06-multimodal-agent',
        '06': '06-multimodal-agent',
        '7': '07-memory-agent',
        '07': '07-memory-agent',
        '8': '08-workflow-agent',
        '08': '08-workflow-agent',
        '9': '09-conversational-agent',
        '09': '09-conversational-agent',
        '10': '10-autonomous-agent',
    }
    slug = demo_map.get(demo_id, demo_id)
    return render_template(f'CHAPTERS/{slug}/demo.html', chapters=CHAPTERS)

# ============================================
# Routes - API
# ============================================

@app.route('/api/chapters')
def get_chapters():
    """Get all chapters (for dynamic loading)"""
    return jsonify(CHAPTERS)

# Tool agent responses (Chapter 2)
TOOL_PROMPTS = {
    '2': {
        'system': """You are a helpful assistant with access to tools.
When you need to perform math, get the date, or analyze text, use the available tools.
Always try to use a tool if the question requires precise calculation or current information."""
    }
}

# Browser agent responses (Chapter 3)
BROWSER_PROMPTS = {
    '3': {
        'system': """You are a browser automation assistant.
You can search the web and browse pages to find information.
Be thorough but concise in your findings."""
    }
}

# Coding agent responses (Chapter 4)
CODING_PROMPTS = {
    '4': {
        'system': """You are a coding assistant that writes and explains Python code.
Provide clear, well-commented code with explanations."""
    }
}

# Research agent responses (Chapter 5)
RESEARCH_PROMPTS = {
    '5': {
        'system': """You are a research assistant that helps gather and synthesize information.
Provide well-structured reports with proper citations."""
    }
}

def get_agent_system_prompt(agent_id: str) -> str:
    """Get the system prompt for a specific agent."""
    prompts = {
        '1': """You are a helpful AI assistant specializing in explaining 
                    AI agent concepts. You're friendly, clear, and provide practical examples.
                    Keep responses concise but informative.""",
        '2': TOOL_PROMPTS.get('2', {}).get('system', ''),
        '3': BROWSER_PROMPTS.get('3', {}).get('system', ''),
        '4': CODING_PROMPTS.get('4', {}).get('system', ''),
        '5': RESEARCH_PROMPTS.get('5', {}).get('system', ''),
    }
    return prompts.get(str(agent_id), prompts['1'])


@app.route('/api/chat/<agent_id>', methods=['POST'])
def chat(agent_id):
    """
    Chat endpoint for all agent demos
    
    Request body:
        {"message": "Your question here"}
    
    Response:
        {"response": "AI's response", "error": null}
        or
        {"response": null, "error": "Error message"}
    """
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': None, 'error': 'No message provided'})
    
    # Route to appropriate agent handler
    handlers = {
        '1': chat_with_qa_bot,
        '2': chat_with_tool_agent,
        '3': chat_with_browser_agent,
        '4': chat_with_coding_agent,
        '5': chat_with_research_agent,
        '6': chat_with_multimodal_agent,
        '7': chat_with_memory_agent,
        '8': chat_with_workflow_agent,
        '9': chat_with_conversational_agent,
        '10': chat_with_autonomous_agent,
    }
    
    handler = handlers.get(str(agent_id))
    if handler:
        return handler(user_message)
    
    return jsonify({'response': None, 'error': f'Unknown agent: {agent_id}'})


def chat_with_tool_agent(message):
    """Tool-using agent (Chapter 2)"""
    if not client:
        # Demo responses
        msg_lower = message.lower()
        if any(p in msg_lower for p in ['calculate', 'math', '%', '+', '-', '*', '/']):
            return jsonify({'response': "I can help with calculations! For example, 15% of 2847 = 427.05. Set OPENAI_API_KEY for full functionality.", 'error': None})
        if any(p in msg_lower for p in ['date', 'today', 'time']):
            from datetime import datetime
            now = datetime.now()
            return jsonify({'response': f"Today's date is {now.strftime('%Y-%m-%d')}. Set OPENAI_API_KEY for full functionality.", 'error': None})
        return jsonify({'response': "I can use tools like calculator, date checker, and text analyzer! Set OPENAI_API_KEY for full functionality.", 'error': None})
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": get_agent_system_prompt('2')},
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


def chat_with_browser_agent(message):
    """Browser automation agent (Chapter 3)"""
    if not client:
        return jsonify({'response': f"I searched the web for '{message}' and found some results. Set OPENAI_API_KEY for full web search functionality.", 'error': None})
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": get_agent_system_prompt('3')},
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


def chat_with_coding_agent(message):
    """Coding agent (Chapter 4)"""
    if not client:
        return jsonify({'response': f"I would write code for '{message}'. Set OPENAI_API_KEY for actual code generation and execution.", 'error': None})
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": get_agent_system_prompt('4')},
                {"role": "user", "content": message}
            ],
            max_tokens=800,
            temperature=0.3
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


def chat_with_research_agent(message):
    """Research assistant agent (Chapter 5)"""
    if not client:
        return jsonify({'response': f"Research report on '{message}': Found multiple sources with relevant information. Set OPENAI_API_KEY for full research synthesis.", 'error': None})
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": get_agent_system_prompt('5')},
                {"role": "user", "content": message}
            ],
            max_tokens=800,
            temperature=0.5
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


# ============================================
# Chapter 6: Multi-Modal Agent Handler
# ============================================

@app.route('/api/vision/<agent_id>', methods=['POST'])
def chat_with_multimodal_agent(agent_id):
    """Multi-modal agent that processes images (Chapter 6)"""
    data = request.get_json()
    image_data = data.get('image', '')
    question = data.get('question', 'What do you see in this image?')
    
    if not image_data:
        return jsonify({'response': None, 'error': 'No image provided'})
    
    if not client:
        # Demo response
        return jsonify({
            'response': f"I would analyze the image and answer: '{question}'. Set OPENAI_API_KEY and use GPT-4V for actual vision capabilities.",
            'error': None
        })
    
    try:
        response = client.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


# ============================================
# Chapter 7: Memory Agent Handler
# ============================================

# Simple in-memory store for demo
_memory_store = {}

@app.route('/api/memory/<agent_id>', methods=['POST'])
def chat_with_memory_agent(agent_id):
    """Memory-augmented agent (Chapter 7)"""
    global _memory_store
    
    data = request.get_json()
    message = data.get('message', '')
    memory = data.get('memory', [])
    
    if not message:
        return jsonify({'response': None, 'error': 'No message provided'})
    
    # Simple demo: remember user preferences
    msg_lower = message.lower()
    
    # Check if user is providing info to remember
    if 'name is' in msg_lower or 'i am' in msg_lower or "i'm" in msg_lower:
        # Extract and store the name
        words = message.split()
        for i, w in enumerate(words):
            if w.lower() in ['name', 'is', 'am', "i'm", 'i']:
                if i + 1 < len(words):
                    potential_name = words[i + 1].rstrip('.,!')
                    if potential_name and len(potential_name) > 1:
                        _memory_store['name'] = potential_name
                        return jsonify({
                            'response': f"Got it! I'll remember that your name is {potential_name}. What else would you like to talk about?",
                            'error': None,
                            'newMemory': f"User name: {potential_name}"
                        })
    
    # Check if user is asking about remembered info
    if 'name' in msg_lower and ('what' in msg_lower or 'my' in msg_lower):
        stored_name = _memory_store.get('name')
        if stored_name:
            return jsonify({
                'response': f"Your name is {stored_name}! I remembered from earlier in our conversation.",
                'error': None
            })
    
    # Default response with memory context
    if not client:
        return jsonify({
            'response': f"I've stored {len(memory)} messages in memory. Ask me questions that reference earlier parts of our conversation!",
            'error': None
        })
    
    try:
        # Build context with memory
        context = "\n".join([f"Memory: {m}" for m in memory[-5:]])
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a helpful AI with memory. Prior context:\n{context}"},
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({
            'response': response.choices[0].message.content,
            'error': None
        })
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


# ============================================
# Chapter 8: Workflow Agent Handler
# ============================================

@app.route('/api/workflow/<agent_id>', methods=['POST'])
def chat_with_workflow_agent(agent_id):
    """Workflow automation agent (Chapter 8)"""
    data = request.get_json()
    task = data.get('task', '')
    step = data.get('step', 1)
    
    if not task:
        return jsonify({'response': None, 'error': 'No task provided'})
    
    # Demo workflow step responses
    step_responses = {
        1: f"📋 Planning: Breaking down '{task[:50]}...' into actionable steps...",
        2: f"🔍 Researching: Gathering information for the task...",
        3: f"⚙️ Processing: Analyzing and synthesizing findings...",
        4: f"📝 Compiling: Creating structured output...",
        5: f"✅ Delivering: Finalizing and presenting results...",
    }
    
    output = step_responses.get(step, f"Executing step {step}...")
    
    if not client:
        return jsonify({'response': output, 'error': None})
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a workflow automation assistant. Execute the given step and describe the result."},
                {"role": "user", "content": f"Task: {task}\nStep: {step}\n{output}"}
            ],
            max_tokens=300,
            temperature=0.5
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': output, 'error': None})


# ============================================
# Chapter 9: Conversational Agent Handler
# ============================================

@app.route('/api/conversation/<agent_id>', methods=['POST'])
def chat_with_conversational_agent(agent_id):
    """Conversational agent with context management (Chapter 9)"""
    data = request.get_json()
    message = data.get('message', '')
    history = data.get('history', [])
    
    if not message:
        return jsonify({'response': None, 'error': 'No message provided'})
    
    msg_lower = message.lower()
    
    # Handle special commands
    if msg_lower in ['clear', 'reset', '/clear']:
        return jsonify({'response': "Conversation cleared! Ready for a fresh start. How can I help you?", 'error': None})
    
    if not client:
        # Demo responses
        if 'hello' in msg_lower or 'hi' in msg_lower:
            return jsonify({'response': "Hello! Great to chat with you. What would you like to discuss?", 'error': None})
        if 'how are you' in msg_lower:
            return jsonify({'response': "I'm doing well, thanks for asking! I'm here to help you with anything you need.", 'error': None})
        if 'thank' in msg_lower:
            return jsonify({'response': "You're welcome! Is there anything else I can help you with?", 'error': None})
        return jsonify({
            'response': f"I understand you're saying: '{message}'. In a full implementation with OPENAI_API_KEY, I'd maintain context across our entire conversation!",
            'error': None
        })
    
    try:
        # Build messages with history
        messages = [
            {"role": "system", "content": "You are a helpful conversational AI assistant. Maintain context across the conversation."}
        ]
        
        # Add history (last 10 messages)
        for h in history[-10:]:
            messages.append(h)
        
        messages.append({"role": "user", "content": message})
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


# ============================================
# Chapter 10: Autonomous Agent Handler
# ============================================

@app.route('/api/autonomous/<agent_id>', methods=['POST'])
def chat_with_autonomous_agent(agent_id):
    """Autonomous decision agent (Chapter 10)"""
    data = request.get_json()
    task = data.get('task', '')
    
    if not task:
        return jsonify({'response': None, 'error': 'No task provided'})
    
    if not client:
        # Demo autonomous response
        return jsonify({
            'response': f"🤔 Thinking about: {task}\n\n📋 Breaking down into steps...\n\n⚡ Step 1: Analyzing requirements\n⚡ Step 2: Planning approach\n⚡ Step 3: Executing...\n\n✅ Goal achieved! (Demo mode - set OPENAI_API_KEY for real autonomous execution)",
            'error': None
        })
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an autonomous AI agent. Break down the task into steps and describe your execution."},
                {"role": "user", "content": f"Task: {task}\n\nBreak this task into specific steps and describe how you would execute them autonomously."}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return jsonify({'response': response.choices[0].message.content, 'error': None})
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})


# ============================================
# QA Bot Handler (for /api/chat/1)
# ============================================

def chat_with_qa_bot(message):
    """
    Simple Q&A Bot using OpenAI API
    
    This is a basic implementation that:
    1. Takes a user message
    2. Sends it to OpenAI's chat API
    3. Returns the assistant's response
    
    In production, you'd want to add:
    - Conversation history
    - Error handling retries
    - Rate limiting
    - Content filtering
    """
    # If no API key configured, return a helpful demo response
    if not client:
        return jsonify({
            'response': get_demo_response(message),
            'error': None
        })
    
    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Use "gpt-4" for better responses
            messages=[
                {
                    "role": "system",
                    "content": """You are a helpful AI assistant specializing in explaining 
                    AI agent concepts. You're friendly, clear, and provide practical examples.
                    Keep responses concise but informative."""
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        # Extract and return the response
        assistant_message = response.choices[0].message.content
        return jsonify({'response': assistant_message, 'error': None})
    
    except Exception as e:
        return jsonify({'response': None, 'error': str(e)})

def get_demo_response(message):
    """
    Demo responses when no API key is configured
    These show what the bot would say if properly configured
    """
    message_lower = message.lower()
    
    # Simple pattern matching for demo
    if 'hello' in message_lower or 'hi' in message_lower:
        return "Hello! 👋 Great to meet you! I'm a Q&A bot built with OpenAI. Ask me anything about AI agents, and I'll do my best to help!"
    
    if 'what' in message_lower and 'agent' in message_lower:
        return """An AI agent is a system that can:
        
1. **Perceive** - Gather information from its environment
2. **Think** - Process information and make decisions  
3. **Act** - Take actions to achieve goals

Think of it like a digital assistant that can not just answer questions, but actually do things for you - like searching the web, writing code, or booking appointments.

This tutorial will teach you how to build 10 different types of AI agents, from simple chatbots to autonomous decision-makers! 🚀"""
    
    if 'how' in message_lower and ('work' in message_lower or 'build' in message_lower):
        return """Great question! Building an AI agent typically involves:

1. **Choose an LLM** - Like GPT-4, Claude, or open-source models
2. **Define the interface** - How users interact with the agent
3. **Add tools (optional)** - Give the agent abilities like web search
4. **Handle responses** - Process and display the agent's outputs

In Chapter 1, we'll start with the simplest possible agent - just a basic chat interface that calls the OpenAI API. Then we'll progressively add complexity!

Want me to explain any specific part in more detail?"""
    
    if 'openai' in message_lower or 'api' in message_lower:
        return """OpenAI provides powerful language models through their API. To use it:

1. Get an API key from https://platform.openai.com/api-keys
2. Install the SDK: `pip install openai`
3. Make API calls with your key

The basic pattern is:
```python
from openai import OpenAI
client = OpenAI(api_key="your-key")
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

The API is pay-per-use and very affordable for most projects. Chapter 1 covers this in detail!"""
    
    if '?' in message:
        return f"""That's a thoughtful question! 🤔

To give you a accurate answer, I'd need a real OpenAI API key configured. But here's what I can tell you:

In a production Q&A bot, you'd typically:
1. **Send** your question to the OpenAI API
2. **Include** relevant context or conversation history
3. **Receive** a contextual response from the AI
4. **Display** it beautifully in the chat interface

Head over to **Chapter 1** to see the full working code with comments explaining every step!"""
    
    return """Interesting! While I don't have a real AI model configured in this demo, I can tell you that in production, your message would be sent to OpenAI's API and I'd generate a contextual response based on the conversation.

To see a fully working demo, you'll need to:
1. Get an OpenAI API key
2. Set it in the `OPENAI_API_KEY` environment variable
3. Restart the Flask server

Or check out Chapter 1 for the complete tutorial with working code! 🤖"""

# ============================================
# Routes - Static Files
# ============================================

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, images)"""
    return send_from_directory('static', filename)

@app.route('/CHAPTERS/<path:filename>')
def serve_chapter_file(filename):
    """Serve chapter-specific files"""
    return send_from_directory('CHAPTERS', filename)

# ============================================
# Error Handlers
# ============================================

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('index.html', chapters=CHAPTERS), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

# ============================================
# Main Entry Point
# ============================================

if __name__ == '__main__':
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     🤖 Build Your Own AI Agent                             ║
║                                                           ║
║     Server running at: http://localhost:5001              ║
║                                                           ║
║     Press Ctrl+C to stop                                  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Run the Flask development server
    # In production, use gunicorn or similar
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True  # Set to False in production
    )
