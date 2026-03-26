// ============================================
// Build Your Own AI Agent - Main JavaScript
// Enhanced with scroll animations, typing effects, counters
// ============================================

// Chat API handler
class ChatDemo {
  constructor(containerId) {
    this.container = document.getElementById(containerId);
    this.messagesContainer = null;
    this.inputField = null;
    this.sendBtn = null;
    this.isLoading = false;
    
    if (this.container) {
      this.init();
    }
  }
  
  init() {
    // Create chat UI
    this.container.innerHTML = `
      <div class="demo-container" style="margin: 0;">
        <div class="demo-header">
          <h3>
            <span style="font-size: 1.5rem;">🤖</span>
            QA Bot Demo
          </h3>
          <div class="demo-status">
            <span class="dot"></span>
            Live Demo
          </div>
        </div>
        <div class="chat-messages" id="chatMessages">
          <div class="message assistant">
            <div class="message-avatar">🤖</div>
            <div class="message-content">
              Hello! I'm a simple Q&A bot powered by OpenAI. Ask me anything and I'll do my best to help!
            </div>
          </div>
        </div>
        <div class="chat-input-area">
          <div class="api-notice">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="8" x2="12" y2="12"></line>
              <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
            <span>This demo uses a placeholder API key. Replace <code>OPENAI_API_KEY</code> in app.py with your actual key to enable responses.</span>
          </div>
          <div class="chat-input-wrapper">
            <input type="text" class="chat-input" id="chatInput" placeholder="Ask me anything..." autocomplete="off">
            <button class="send-btn" id="sendBtn">
              Send
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>
        </div>
      </div>
    `;
    
    this.messagesContainer = document.getElementById('chatMessages');
    this.inputField = document.getElementById('chatInput');
    this.sendBtn = document.getElementById('sendBtn');
    
    // Event listeners
    this.sendBtn.addEventListener('click', () => this.sendMessage());
    this.inputField.addEventListener('keypress', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });
  }
  
  scrollToBottom() {
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
  }
  
  addMessage(role, content) {
    const avatar = role === 'user' ? '👤' : '🤖';
    const messageEl = document.createElement('div');
    messageEl.className = `message ${role}`;
    messageEl.innerHTML = `
      <div class="message-avatar">${avatar}</div>
      <div class="message-content">${this.escapeHtml(content)}</div>
    `;
    this.messagesContainer.appendChild(messageEl);
    this.scrollToBottom();
  }
  
  showTyping() {
    const typingEl = document.createElement('div');
    typingEl.className = 'message assistant';
    typingEl.id = 'typingIndicator';
    typingEl.innerHTML = `
      <div class="message-avatar">🤖</div>
      <div class="message-content">
        <div class="typing-indicator">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    `;
    this.messagesContainer.appendChild(typingEl);
    this.scrollToBottom();
  }
  
  hideTyping() {
    const typing = document.getElementById('typingIndicator');
    if (typing) typing.remove();
  }
  
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
  
  async sendMessage() {
    const message = this.inputField.value.trim();
    if (!message || this.isLoading) return;
    
    this.isLoading = true;
    this.sendBtn.disabled = true;
    this.inputField.value = '';
    
    // Add user message
    this.addMessage('user', message);
    
    // Show typing indicator
    this.showTyping();
    
    try {
      const response = await fetch('/api/chat/1', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message }),
      });
      
      const data = await response.json();
      
      this.hideTyping();
      
      if (data.error) {
        this.addMessage('assistant', `Error: ${data.error}`);
      } else {
        // Stream response animation
        await this.streamResponse(data.response);
      }
    } catch (error) {
      this.hideTyping();
      this.addMessage('assistant', 'Sorry, there was an error connecting to the server. Make sure the Flask server is running.');
    }
    
    this.isLoading = false;
    this.sendBtn.disabled = false;
    this.inputField.focus();
  }
  
  async streamResponse(text) {
    // Simulate streaming for demo effect
    const messageEl = document.createElement('div');
    messageEl.className = 'message assistant';
    messageEl.innerHTML = `
      <div class="message-avatar">🤖</div>
      <div class="message-content"><span class="stream-text"></span></div>
    `;
    this.messagesContainer.appendChild(messageEl);
    
    const streamSpan = messageEl.querySelector('.stream-text');
    const chars = text.split('');
    
    for (let i = 0; i < chars.length; i++) {
      streamSpan.textContent += chars[i];
      this.scrollToBottom();
      // Small delay for streaming effect
      if (i % 3 === 0) {
        await new Promise(r => setTimeout(r, 5));
      }
    }
  }
}

// ============================================
// Scroll Animation Observer
// ============================================

function initScrollAnimations() {
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const delay = entry.target.dataset.delay || 0;
        setTimeout(() => {
          entry.target.classList.add('visible');
        }, delay);
      }
    });
  }, observerOptions);
  
  // Observe elements with data-animate attribute
  document.querySelectorAll('[data-animate]').forEach(el => {
    observer.observe(el);
  });
  
  // Also observe feature cards and chapter cards
  document.querySelectorAll('.feature-card, .chapter-card').forEach(el => {
    observer.observe(el);
  });
}

// ============================================
// Terminal Typing Animation
// ============================================

function initTerminalAnimation() {
  const terminalLines = [
    { type: 'command', text: 'python code.py', delay: 500 },
    { type: 'output', text: 'Starting QA Bot...', delay: 1200 },
    { type: 'output', text: 'Connecting to OpenAI API...', delay: 1800 },
    { type: 'success', text: '✓ Ready! Ask me anything:', delay: 2500 },
    { type: 'prompt', text: '❯', delay: 3200 },
    { type: 'command', text: 'What is an AI agent?', delay: 3500 },
    { type: 'success', text: '→ AI agents are systems that PERCEIVE, THINK, and ACT', delay: 4500 },
    { type: 'output', text: '   ✓ Perception: gather information from environment', delay: 5200 },
    { type: 'output', text: '   ✓ Thinking: process information & make decisions', delay: 5800 },
    { type: 'output', text: '   ✓ Acting: execute tasks to achieve goals', delay: 6400 },
    { type: 'prompt', text: '❯', delay: 7200 },
    { type: 'command', text: 'quit', delay: 7500 },
    { type: 'output', text: 'Goodbye! 👋', delay: 8000 },
  ];
  
  const terminalBody = document.getElementById('terminalBody');
  if (!terminalBody) return;
  
  terminalLines.forEach((line, index) => {
    setTimeout(() => {
      const lineEl = document.createElement('div');
      lineEl.className = 'terminal-line';
      
      let spanClass = '';
      let content = line.text;
      
      if (line.type === 'prompt') {
        spanClass = 'prompt';
      } else if (line.type === 'command') {
        spanClass = 'command';
      } else if (line.type === 'output') {
        spanClass = 'output';
      } else if (line.type === 'success') {
        spanClass = 'success';
      }
      
      lineEl.innerHTML = `<span class="${spanClass}">${content}</span>`;
      terminalBody.appendChild(lineEl);
      
      // Trigger animation
      requestAnimationFrame(() => {
        lineEl.classList.add('animate-in');
      });
    }, line.delay);
  });
}

// ============================================
// Counter Animation
// ============================================

function initCounterAnimations() {
  const counters = document.querySelectorAll('.stat-number');
  
  const observerOptions = {
    threshold: 0.5
  };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const counter = entry.target;
        const target = parseInt(counter.dataset.count, 10);
        animateCounter(counter, target);
        observer.unobserve(counter);
      }
    });
  }, observerOptions);
  
  counters.forEach(counter => observer.observe(counter));
}

function animateCounter(element, target) {
  const duration = 2000; // 2 seconds
  const start = 0;
  const startTime = performance.now();
  
  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    
    // Ease out cubic
    const easeOut = 1 - Math.pow(1 - progress, 3);
    const current = Math.floor(start + (target - start) * easeOut);
    
    element.textContent = current.toLocaleString();
    
    if (progress < 1) {
      requestAnimationFrame(update);
    } else {
      element.textContent = target.toLocaleString();
    }
  }
  
  requestAnimationFrame(update);
}

// ============================================
// Copy to Clipboard
// ============================================

function initCopyButtons() {
  document.querySelectorAll('.copy-btn').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      e.preventDefault();
      const textToCopy = btn.dataset.copy;
      
      if (!textToCopy) return;
      
      try {
        await navigator.clipboard.writeText(textToCopy);
        
        // Visual feedback
        btn.classList.add('copied');
        const originalHTML = btn.innerHTML;
        btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
        
        setTimeout(() => {
          btn.classList.remove('copied');
          btn.innerHTML = originalHTML;
        }, 2000);
      } catch (err) {
        console.error('Failed to copy:', err);
      }
    });
  });
}

// ============================================
// Smooth Scroll for Anchor Links
// ============================================

function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });
}

// ============================================
// Run in Terminal Button
// ============================================

function initRunButtons() {
  document.querySelectorAll('.run-in-terminal').forEach(btn => {
    btn.addEventListener('click', () => {
      // Show a notification that this would run the code
      const notification = document.createElement('div');
      notification.className = 'terminal-notification';
      notification.innerHTML = `
        <span>🚀 Running in terminal...</span>
        <code>python code.py</code>
      `;
      document.body.appendChild(notification);
      
      setTimeout(() => {
        notification.classList.add('show');
      }, 100);
      
      setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
      }, 3000);
    });
  });
}

// ============================================
// Initialize Everything
// ============================================

document.addEventListener('DOMContentLoaded', () => {
  // Initialize chat demo if present
  const chatContainer = document.getElementById('chatDemo');
  if (chatContainer) {
    new ChatDemo('chatDemo');
  }
  
  // Initialize features
  initScrollAnimations();
  initTerminalAnimation();
  initCounterAnimations();
  initCopyButtons();
  initSmoothScroll();
  initRunButtons();
  
  // Add terminal notification styles dynamically
  const style = document.createElement('style');
  style.textContent = `
    .terminal-notification {
      position: fixed;
      bottom: 2rem;
      right: 2rem;
      background: var(--bg-secondary);
      border: 1px solid var(--accent-green);
      border-radius: 12px;
      padding: 1rem 1.5rem;
      display: flex;
      align-items: center;
      gap: 1rem;
      font-size: 0.9rem;
      opacity: 0;
      transform: translateY(20px);
      transition: all 0.3s ease;
      z-index: 9999;
      box-shadow: 0 10px 40px rgba(34, 197, 94, 0.2);
    }
    .terminal-notification.show {
      opacity: 1;
      transform: translateY(0);
    }
    .terminal-notification code {
      background: var(--bg-tertiary);
      padding: 0.25rem 0.5rem;
      border-radius: 4px;
      color: var(--accent-cyan);
    }
  `;
  document.head.appendChild(style);
});
