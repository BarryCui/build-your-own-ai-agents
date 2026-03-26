# Chapter 5: Research Assistant Agent

> **Difficulty:** ⭐⭐ Intermediate  
> **Status:** ✅ Ready  
> **Estimated Time:** 35 minutes  

## 🎯 Overview

In this chapter, you'll build a **Research Assistant Agent** — an AI system that automates the research process by searching multiple sources, extracting key information, summarizing content, and compiling well-organized reports. Unlike a simple search tool that returns a list of links, a research agent synthesizes information from many sources into coherent, structured knowledge.

This is the architecture behind tools like Perplexity.ai, academic research assistants, competitive intelligence platforms, and AI-powered journalism tools.

## 🧠 What You'll Learn

- How to build a multi-stage research pipeline
- Query expansion and sub-topic decomposition
- Multi-source search aggregation
- Content extraction and summarization
- Citation management and source tracking
- Report generation from structured findings

---

## 📚 Theory Section: How Research Automation Works

### The Research Process as a Pipeline

Human researchers follow a structured process:

```
1. Understand the topic
   ↓
2. Break it into sub-questions
   ↓
3. Search for information on each sub-question
   ↓
4. Read and extract key points from sources
   ↓
5. Cross-reference and verify information
   ↓
6. Synthesize into a coherent report
   ↓
7. Cite sources properly
```

A research agent automates each step:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Research Agent Pipeline                          │
│                                                                      │
│  Topic Input: "AI ethics in healthcare"                             │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 1: Query Expansion                                        │  │
│  │                                                                  │  │
│  │ Decompose into sub-topics:                                      │  │
│  │ • AI bias in medical diagnosis                                 │  │
│  │ • Patient privacy with AI systems                               │  │
│  │ • Regulatory frameworks for healthcare AI                      │  │
│  │ • Case studies: AI in radiology                                 │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 2: Multi-Source Search                                    │  │
│  │                                                                  │  │
│  │ Search each sub-topic across multiple engines:                  │  │
│  │ • Google Scholar (academic)                                     │  │
│  │ • News sites (current events)                                   │  │
│  │ • Official documentation (regulations)                         │  │
│  │ • Wikipedia (overview)                                          │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 3: Content Extraction                                     │  │
│  │                                                                  │  │
│  │ For each source:                                                │  │
│  │ • Fetch the page                                                │  │
│  │ • Extract title, main content, key facts                        │  │
│  │ • Score reliability                                            │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 4: Summarization & Synthesis                             │  │
│  │                                                                  │  │
│  │ Use LLM to:                                                     │  │
│  │ • Summarize each source                                         │  │
│  │ • Identify common themes                                       │  │
│  │ • Note conflicting information                                  │  │
│  │ • Extract key statistics and quotes                            │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 5: Report Generation                                      │  │
│  │                                                                  │  │
│  │ Compile into structured report:                                 │  │
│  │ • Executive summary                                            │  │
│  │ • Key findings by topic                                         │  │
│  │ • Analysis and insights                                         │  │
│  │ • Recommendations                                              │  │
│  │ • Full citations                                               │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  Final Research Report                                               │
└─────────────────────────────────────────────────────────────────────┘
```

### Query Expansion Strategies

A single broad query often misses relevant information. Research agents expand queries:

**1. Sub-topic decomposition:**
```
Original: "climate change"
Expanded:
  - "causes of climate change"
  - "effects of climate change on agriculture"
  - "climate change policy United States"
  - "renewable energy transition"
  - "climate change mitigation strategies"
```

**2. Synonym and related term expansion:**
```
Original: "car safety"
Expanded:
  - car safety OR vehicle safety
  - automotive safety features
  - crash test ratings
  - seat belt effectiveness
```

**3. Question reformulation:**
```
Original: "Python list comprehension"
Expanded:
  - "What is Python list comprehension?"
  - "How to use list comprehension in Python?"
  - "Python list comprehension vs for loop"
  - "List comprehension examples Python"
```

### Source Quality Assessment

Not all sources are equal. Research agents typically score sources:

| Source Type | Reliability Score | Notes |
|-------------|------------------|-------|
| Peer-reviewed academic papers | 0.9–1.0 | Highest credibility |
| Government publications | 0.85–0.95 | Generally reliable |
| Major news outlets | 0.7–0.9 | Varies by outlet |
| Industry reports | 0.6–0.8 | May have bias |
| Blogs/personal sites | 0.2–0.5 | Verify claims |
| Social media | 0.1–0.3 | Generally unreliable |

**Assessment criteria:**
1. **Authority**: Who wrote it? What are their credentials?
2. **Accuracy**: Can claims be verified?
3. **Currency**: When was it published? Is it still current?
4. **Coverage**: Does it cover the topic comprehensively?
5. **Objectivity**: Is there obvious bias or agenda?

### Content Extraction Techniques

Once a page is fetched, extract the relevant content:

```python
from bs4 import BeautifulSoup

def extract_main_content(html: str) -> str:
    """Extract the main body text from a web page."""
    soup = BeautifulSoup(html, 'html.parser')
    
    # Remove script, style, nav, footer elements
    for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
        tag.decompose()
    
    # Try to find the main content area
    main = soup.find('main') or soup.find('article') or soup.find('body')
    
    # Extract paragraphs
    paragraphs = main.find_all('p') if main else soup.find_all('p')
    
    # Filter out short paragraphs (navigation, ads, etc.)
    meaningful = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 100]
    
    return '\n\n'.join(meaningful)
```

### Summarization Approaches

**1. Extractive summarization** (selecting important sentences):
```python
def extractive_summary(text: str, num_sentences: int = 5) -> str:
    """
    Extract the most important sentences from text.
    Uses a simple approach: prefer sentences with rare, content-rich words.
    """
    sentences = text.split('.')
    # Score each sentence by word uniqueness
    scored = []
    for sent in sentences:
        words = set(sent.lower().split())
        score = len(words) / (len(sent.split()) + 1)  # Unique words ratio
        scored.append((score, sent))
    
    scored.sort(reverse=True)
    top = [s for _, s in scored[:num_sentences]]
    return '. '.join(top) + '.'
```

**2. Abstractive summarization** (LLM-generated):
```python
def abstractive_summary(text: str, max_length: int = 200) -> str:
    """Use LLM to generate a summary of the text."""
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{
            "role": "user",
            "content": f"Summarize the following text in {max_length} characters:\n\n{text[:4000]}"
        }]
    )
    return response.choices[0].message.content
```

---

## 📖 The Code Explained (Line-by-Line)

### 1. Query Generator

```python
def expand_query(topic: str, num_subtopics: int = 5) -> List[str]:
    """
    Break a broad topic into specific sub-topic queries.
    
    In a production system, this would use an LLM to generate
    semantically diverse sub-topics. Here we use a template-based approach.
    """
    templates = [
        f"Overview of {topic}",
        f"{topic} causes and factors",
        f"{topic} effects and impact",
        f"{topic} latest news and developments",
        f"{topic} best practices and solutions",
        f"{topic} regulations and policies",
        f"{topic} expert opinions and analysis",
    ]
    
    # In production, use LLM:
    # response = openai.chat.completions.create(
    #     messages=[{
    #         "role": "user",
    #         "content": f"Break '{topic}' into {num_subtopics} specific research questions"
    #     }]
    # )
    # return parse_questions(response)
    
    return templates[:num_subtopics]
```

**Note:** This is a simplified version. A production system would use an LLM to generate diverse, non-overlapping sub-topics based on the actual research landscape.

### 2. Multi-Source Fetcher

```python
def fetch_multiple_sources(queries: List[str], max_results_per_query: int = 3) -> List[Dict]:
    """
    Search for each query and collect results.
    
    Returns a list of source dictionaries with:
    - title, url, snippet, query (what was searched), source_name
    """
    all_results = []
    
    for query in queries:
        # Use DuckDuckGo HTML search (no API key required)
        try:
            results = search_duckduckgo(query, num_results=max_results_per_query)
            for r in results:
                r['query'] = query  # Track which query found this
                r['source_name'] = extract_domain(r['url'])
            all_results.extend(results)
        except Exception as e:
            print(f"Search failed for '{query}': {e}")
            continue
    
    # Deduplicate by URL
    seen_urls = set()
    unique_results = []
    for r in all_results:
        if r['url'] not in seen_urls:
            seen_urls.add(r['url'])
            unique_results.append(r)
    
    return unique_results
```

**Key technique:** We track which query found each result. This helps later when attributing findings to specific aspects of the topic.

### 3. Content Analyzer

```python
def analyze_content(url: str, focus_questions: List[str] = None) -> Dict:
    """
    Fetch a URL and extract key information.
    
    Args:
        url: The page URL to analyze
        focus_questions: Optional list of specific questions to answer from this source
    
    Returns:
        Dict with title, content, key_facts, reliability_score
    """
    try:
        # Fetch the page
        content = fetch_page_content(url)
        soup = BeautifulSoup(content, 'html.parser')
        
        # Extract title
        title = soup.title.string if soup.title else extract_domain(url)
        
        # Extract main text
        main_text = extract_main_content(content)
        
        # Calculate reliability score based on domain
        reliability = score_source_reliability(url)
        
        # If focus questions provided, try to answer them
        answers = {}
        if focus_questions:
            for q in focus_questions:
                answers[q] = find_answer_in_text(main_text, q)
        
        return {
            'url': url,
            'title': title,
            'content': main_text[:2000],  # Limit content length
            'reliability': reliability,
            'answers': answers,
            'word_count': len(main_text.split())
        }
    
    except Exception as e:
        return {'url': url, 'error': str(e)}
```

### 4. Report Synthesizer

```python
def synthesize_report(topic: str, sources: List[Dict], findings: List[Dict]) -> str:
    """
    Compile research findings into a structured report.
    
    In a production system, this would use an LLM to generate
    a well-written, coherent report from the raw findings.
    """
    report = []
    
    # Header
    report.append(f"# Research Report: {topic}")
    report.append(f"\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    report.append(f"\n*Sources analyzed: {len(sources)}*")
    
    # Executive Summary
    report.append("\n## Executive Summary\n")
    report.append(f"This report provides an overview of {topic}, "
                  f"drawing from {len(sources)} sources including web articles, "
                  f"news reports, and authoritative publications.")
    
    # Key Findings
    report.append("\n## Key Findings\n")
    for i, finding in enumerate(findings[:5], 1):  # Top 5 findings
        report.append(f"\n### {i}. {finding.get('title', 'Finding')}\n")
        report.append(finding.get('summary', 'No summary available.'))
        if finding.get('source'):
            report.append(f"\n*Source: {finding['source']}*")
    
    # Detailed Analysis
    report.append("\n## Detailed Analysis\n")
    for source in sources[:10]:  # Top 10 sources
        if 'error' in source:
            continue
        report.append(f"\n### {source.get('title', 'Untitled')}\n")
        report.append(f"**URL:** {source.get('url')}\n")
        report.append(f"**Reliability:** {source.get('reliability', 'Unknown')}/10\n")
        report.append(f"\n{source.get('content', '')[:500]}...\n")
    
    # Conclusions
    report.append("\n## Conclusions\n")
    report.append("\nBased on this research, the following conclusions can be drawn...")
    
    # References
    report.append("\n## References\n")
    for i, source in enumerate(sources, 1):
        if 'error' not in source:
            report.append(f"\n{i}. {source.get('title', 'Untitled')} - {source.get('url')}")
    
    return '\n'.join(report)
```

---

## 🔧 Key Components

### Source Reliability Scoring

```python
def score_source_reliability(url: str) -> float:
    """
    Score a source URL from 0.0 to 1.0 based on domain reputation.
    """
    high_trust = [
        'gov', 'edu', 'org',  # Government, education, established nonprofits
        'nih.gov', 'cdc.gov', 'who.int',  # Health authorities
        'nature.com', 'science.org', 'arxiv.org',  # Academic
        'reuters.com', 'apnews.com', 'bbc.com',  # Major news
    ]
    
    medium_trust = [
        'wikipedia.org',
        'medium.com',
        'techcrunch.com', 'wired.com', 'theverge.com',
        'nytimes.com', 'wsj.com', 'washingtonpost.com',
    ]
    
    low_trust = [
        'blogspot.com', 'wordpress.com',
        'twitter.com', 'facebook.com', 'reddit.com',
    ]
    
    url_lower = url.lower()
    
    for domain in high_trust:
        if domain in url_lower:
            return 0.9
    
    for domain in medium_trust:
        if domain in url_lower:
            return 0.7
    
    for domain in low_trust:
        if domain in url_lower:
            return 0.4
    
    return 0.5  # Default unknown
```

### Progress Tracking

```python
from datetime import datetime

class ResearchProgress:
    """Track progress of a research session."""
    
    def __init__(self, total_queries: int, total_sources: int):
        self.total_queries = total_queries
        self.total_sources = total_sources
        self.completed_queries = 0
        self.completed_sources = 0
        self.start_time = datetime.now()
    
    def update_query(self, completed: int):
        self.completed_queries = completed
        self.print_progress()
    
    def update_source(self, completed: int):
        self.completed_sources = completed
        self.print_progress()
    
    def print_progress(self):
        elapsed = (datetime.now() - self.start_time).seconds
        query_pct = (self.completed_queries / self.total_queries * 100) if self.total_queries else 0
        source_pct = (self.completed_sources / self.total_sources * 100) if self.total_sources else 0
        
        print(f"\r🔍 Queries: [{query_pct:.0f}%] 📄 Sources: [{source_pct:.0f}%] ⏱️ {elapsed}s", end='')
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai requests beautifulsoup4
```

### 2. Set Your API Key

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Research Agent

```bash
python code.py
```

### 4. Try It Out

```
💻 Research Agent - Chapter 5 Demo
===================================

Enter a research topic (or 'quit' to exit): AI ethics in healthcare

🔍 Starting research on: AI ethics in healthcare
📊 Progress: Queries [0%] Sources [0%]

✅ Query expansion: 5 sub-topics generated
🔍 Searching sub-topic 1/5: Overview of AI ethics in healthcare
🔍 Searching sub-topic 2/5: AI bias in medical diagnosis
...

📄 Fetched 15 sources
📝 Analyzing content...
📋 Compiling report...

📊 Research Report: AI ethics in healthcare
=========================================

## Executive Summary
...
```

---

## 🎯 Exercises

### Exercise 1: Add Google Scholar Search (Easy)
**Goal:** Add academic paper search to the research pipeline.

```python
def search_google_scholar(query, num_results=5):
    """Search Google Scholar for academic papers."""
    # Use SerpAPI or scrape scholar.google.com (if allowed)
    pass
```

### Exercise 2: Build a Citation Extractor (Medium)
**Goal:** Extract citations and references from research papers.

```python
def extract_citations(text: str) -> List[str]:
    """Extract citation references from academic text."""
    # Look for patterns like [1], (Smith et al., 2020), etc.
    pass
```

### Exercise 3: Implement Sentiment Analysis on Sources (Medium)
**Goal:** Analyze the tone of sources (positive, negative, neutral).

```python
def analyze_source_tone(text: str) -> str:
    """Determine if a source is positive, negative, or neutral."""
    # Use keyword analysis or LLM
    pass
```

### Exercise 4: Build a Fact Checker (Hard)
**Goal:** Cross-reference claims across multiple sources.

```python
def fact_check(claim: str, sources: List[Dict]) -> Dict:
    """
    Check if a claim is supported by sources.
    
    Returns:
    - supported: bool
    - supporting_sources: List[str]
    - contradicting_sources: List[str]
    """
    pass
```

### Exercise 5: Create a Real-Time News Monitor (Hard)
**Goal:** Continuously monitor news sources for new articles on a topic.

```python
def monitor_news(topic: str, interval_seconds: int = 3600):
    """
    Monitor news sources for new articles on a topic.
    Runs indefinitely, printing new articles as they appear.
    """
    seen_urls = set()
    while True:
        new_articles = search_news(topic)
        for article in new_articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                print(f"🆕 New article: {article['title']}")
        time.sleep(interval_seconds)
```

---

## 🔧 Troubleshooting Guide

### Problem: "Access Denied" when fetching pages

**Cause:** The site blocks automated requests.

**Fixes:**
1. Add proper User-Agent header
2. Add delays between requests
3. Try a different source
4. Use a proxy service

### Problem: Search returns irrelevant results

**Cause:** Query is too broad or poorly formulated.

**Fixes:**
1. Break into more specific sub-topics
2. Use quotes for exact phrase matching
3. Add negative keywords (e.g., "-movies")
4. Try different search engines

### Problem: Content extraction gets ads/navigation

**Cause:** The page has lots of non-content elements.

**Fixes:**
```python
# More aggressive filtering
for tag in soup(['script', 'style', 'nav', 'footer', 'header', 
                 'aside', 'div.ad', 'div.sidebar', 'div.comments']):
    tag.decompose()

# Only keep article or main content
main = soup.find('article') or soup.find(class_='article-body')
```

### Problem: Report is too long / runs out of tokens

**Cause:** Too many sources included in the report.

**Fixes:**
1. Limit the number of sources (top 10–20 most relevant)
2. Truncate content per source (first 500 words)
3. Use extractive summarization to condense

### Problem: Duplicate information from multiple sources

**Cause:** Same story picked up by many outlets.

**Fixes:**
1. Deduplicate by URL (already done in code)
2. Cluster similar articles and pick one representative
3. Use `nltk` or `sklearn` for semantic deduplication

---

## 💡 Extension Ideas

### 1. Visual Research Dashboard
Generate an HTML dashboard with clickable findings:

```python
def generate_html_report(topic: str, findings: List[Dict]) -> str:
    """Generate an interactive HTML research report."""
    html = f"<h1>{topic}</h1>"
    for finding in findings:
        html += f"<div class='finding'>"
        html += f"<h2>{finding['title']}</h2>"
        html += f"<p>{finding['summary']}</p>"
        html += f"<a href='{finding['url']}'>Source</a>"
        html += f"</div>"
    return html
```

### 2. Research Alerts
Email or Slack notifications when new relevant research appears:

```python
def send_alert(new_sources: List[Dict]):
    """Send notification about new research findings."""
    # Integrate with SendGrid, Twilio, Slack API, etc.
    pass
```

### 3. Comparative Analysis
Side-by-side comparison of sources on controversial topics:

```python
def comparative_analysis(topic: str, sources: List[Dict]) -> Dict:
    """Compare how different sources cover the same topic."""
    # Identify points of agreement and disagreement
    pass
```

### 4. Research Database
Store all research in SQLite for future reference:

```python
import sqlite3

def save_to_database(topic: str, findings: List[Dict]):
    """Save research results to local database."""
    conn = sqlite3.connect('research.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS research
                  (topic, title, content, url, reliability, date)''')
    for f in findings:
        c.execute('INSERT INTO research VALUES (?,?,?,?,?,?)',
                  (topic, f['title'], f['content'], f['url'], 
                   f['reliability'], datetime.now().isoformat()))
    conn.commit()
```

### 5. AI Research Assistant Chat
Combine with conversational agent (Ch09) for interactive research:

```python
def research_chatbot():
    """A chatbot that can research topics on demand."""
    # User asks question → Agent researches → Returns summary
    # User can ask follow-ups → Agent digs deeper
    pass
```

---

## 🌍 Real-World Use Cases

### 1. Academic Literature Review
Researchers use tools like Semantic Scholar and Connected Papers to:
- Find relevant papers on a topic
- Map citation relationships
- Identify key authors and venues
- Track the evolution of ideas

### 2. Competitive Intelligence
Companies monitor:
- Competitor product launches
- Industry trends and market shifts
- Regulatory changes
- Customer sentiment

### 3. Due Diligence
Investment firms research:
- Company backgrounds and leadership
- Financial health and filings
- Legal issues and litigation
- Industry positioning

### 4. Investigative Journalism
Reporters use research agents to:
- Gather background on subjects
- Verify claims from multiple sources
- Track relationships between entities
- Build comprehensive timelines

### 5. Legal Discovery
Lawyers use research to:
- Find relevant precedents
- Track regulatory changes
- Research opposing counsel
- Gather evidence for cases

---

## 📚 Further Reading

- [Semantic Scholar API](https://api.semanticscholar.org/) — Academic paper search
- [Connected Papers](https://www.connectedpapers.com/) — Visual citation maps
- [Zotero](https://www.zotero.org/) — Research management tool
- [Web of Science](https://www.webofscience.com/) — Academic citation database
- [Google Scholar](https://scholar.google.com/) — Academic search engine
- [Research Paper: Automated Literature Review](https://arxiv.org/abs/2401.13066) — AI for literature review

---

## 🚢 Next Steps

Now that your agent can research, consider adding:

1. **Multi-modal input** — Analyze images, charts, and figures (Ch06)
2. **Memory** — Remember previous research sessions (Ch07)
3. **Workflow automation** — Chain research with other tasks (Ch08)
4. **Conversational interface** — Interactive research dialogue (Ch09)
5. **Autonomous agents** — Self-directed research projects (Ch10)

---

**[← Back to Main README](../README.md) | [Chapter 6: Multi-Modal Agent →](../06-multimodal-agent/)**

**[← Previous Chapter](../04-coding-agent/README.md) | [Next Chapter →](../06-multimodal-agent/README.md)**
