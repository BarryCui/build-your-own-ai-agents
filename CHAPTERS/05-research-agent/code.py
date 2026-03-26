"""
Chapter 5: Research Assistant Agent
====================================

An AI agent that automates research by searching multiple sources,
summarizing content, and compiling well-organized reports.

This chapter covers:
- Breaking research topics into search queries
- Searching multiple sources in parallel
- Extracting key information from web pages
- Synthesizing findings into structured reports
- Proper citation and source tracking

Usage:
    python code.py

Requirements:
    pip install openai requests beautifulsoup4

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key (for summarization)
"""

import os
import json
import time
import re
from datetime import datetime
from typing import List, Dict, Optional
from collections import defaultdict

# Optional dependencies
try:
    import requests
    from bs4 import BeautifulSoup
    WEB_AVAILABLE = True
except ImportError:
    WEB_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# ============================================
# Configuration
# ============================================

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_AVAILABLE and OPENAI_API_KEY != "YOUR_API_KEY_HERE" else None

# Search configuration
MAX_SOURCES = 5
MAX_SEARCH_RESULTS = 8
REQUEST_DELAY = 1.5  # Rate limiting

# Browser headers
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}

# ============================================
# Web Search Functions
# ============================================

def search_web(query: str, num_results: int = 5) -> List[Dict]:
    """
    Search the web for a query and return results.
    
    Args:
        query: Search query
        num_results: Number of results to return
    
    Returns:
        List of search results with title, url, snippet
    """
    if not WEB_AVAILABLE:
        return get_mock_search_results(query)
    
    try:
        import urllib.parse
        url = f"https://duckduckgo.com/html/?q={urllib.parse.quote_plus(query)}"
        
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        results = []
        for result in soup.select('.result')[:num_results]:
            link = result.select_one('.result__a')
            snippet = result.select_one('.result__snippet')
            if link:
                results.append({
                    'title': link.get_text(strip=True),
                    'url': link.get('href', ''),
                    'snippet': snippet.get_text(strip=True) if snippet else ''
                })
        
        return results if results else get_mock_search_results(query)
    
    except Exception as e:
        print(f"Search error: {e}")
        return get_mock_search_results(query)


def get_mock_search_results(query: str) -> List[Dict]:
    """Return mock search results for demo."""
    return [
        {
            'title': f'Comprehensive Guide to {query.title()}',
            'url': 'https://example.com/guide',
            'snippet': f'A thorough exploration of {query}, covering key concepts, best practices, and real-world applications.'
        },
        {
            'title': f'{query.title()} - Wikipedia',
            'url': 'https://en.wikipedia.org/wiki/Artificial_intelligence',
            'snippet': f'Wikipedia article providing an overview of {query}, including history, applications, and related topics.'
        },
        {
            'title': f'The Future of {query.title()}',
            'url': 'https://example.com/future',
            'snippet': f'Expert analysis on where {query} is headed, with predictions for the next decade.'
        },
        {
            'title': f'Understanding {query.title()} for Beginners',
            'url': 'https://example.com/beginners',
            'snippet': f'A beginner-friendly introduction to {query}, explaining fundamental concepts in plain language.'
        }
    ]


# ============================================
# Content Extraction
# ============================================

def fetch_and_extract(url: str) -> Dict:
    """
    Fetch a URL and extract key content.
    
    Args:
        url: URL to fetch
    
    Returns:
        Dict with title, text, and key points
    """
    if not WEB_AVAILABLE:
        return get_mock_content(url)
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            element.decompose()
        
        # Get title
        title = soup.title.string if soup.title else 'Untitled'
        
        # Get main content
        main = soup.find('main') or soup.find('article') or soup.find('body')
        text = main.get_text(separator='\n', strip=True) if main else ''
        
        # Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return {
            'title': title.strip(),
            'url': url,
            'text': text[:3000],  # Limit length
            'fetched_at': datetime.now().isoformat()
        }
    
    except Exception as e:
        return {
            'title': 'Error',
            'url': url,
            'text': f'Failed to fetch: {e}',
            'fetched_at': datetime.now().isoformat()
        }


def get_mock_content(url: str) -> Dict:
    """Return mock content for demo."""
    return {
        'title': f'Article from {url}',
        'url': url,
        'text': '''This is mock content for demonstration purposes.

Key Points:
1. First major point about the topic
2. Second important consideration
3. Third key insight
4. Additional relevant information

The article discusses various aspects of the subject matter,
presenting research findings, expert opinions, and practical
applications. Key themes include innovation, implementation,
and future directions.''',
        'fetched_at': datetime.now().isoformat()
    }


# ============================================
# Query Expansion
# ============================================

def expand_query(topic: str) -> List[str]:
    """
    Break a research topic into specific search queries.
    
    Args:
        topic: The broad research topic
    
    Returns:
        List of specific search queries
    """
    queries = [
        f"{topic} overview",
        f"{topic} latest research 2024",
        f"{topic} best practices",
        f"{topic} challenges and solutions",
        f"{topic} future trends"
    ]
    
    return queries[:MAX_SOURCES]


# ============================================
# AI Summarization
# ============================================

def summarize_content(content: str, focus: str = "") -> str:
    """
    Use OpenAI to summarize content.
    
    Args:
        content: Text to summarize
        focus: Optional focus area
    
    Returns:
        AI-generated summary
    """
    if not openai_client:
        # Simple extractive summarization for demo
        lines = content.split('\n')
        key_lines = [l for l in lines if len(l) > 30][:5]
        return '\n'.join(key_lines) if key_lines else content[:500]
    
    try:
        prompt = f"""Summarize the following content{f' focusing on {focus}' if focus else ''}.

Content:
{content[:2000]}

Provide a clear, structured summary with key points."""

        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a research assistant that summarizes content clearly."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.5
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Summary failed: {e}"


def generate_report(topic: str, findings: List[Dict]) -> str:
    """
    Generate a structured research report from findings.
    
    Args:
        topic: Research topic
        findings: List of source findings
    
    Returns:
        Formatted research report
    """
    if not openai_client:
        return generate_demo_report(topic, findings)
    
    try:
        # Compile findings for the report
        sources_text = "\n\n".join([
            f"Source {i+1}: {f['title']}\nURL: {f['url']}\nContent: {f['text'][:500]}"
            for i, f in enumerate(findings)
        ])
        
        prompt = f"""Generate a comprehensive research report on: {topic}

Based on the following sources:

{sources_text}

Create a well-structured report with:
1. Executive Summary
2. Key Findings
3. Detailed Analysis
4. Conclusions & Recommendations
5. Source Citations

Be thorough and cite your sources."""

        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a research assistant that generates comprehensive, well-structured reports."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.5
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Report generation failed: {e}"


def generate_demo_report(topic: str, findings: List[Dict]) -> str:
    """Generate a demo report when no API key available."""
    report = f"""# Research Report: {topic}

## Executive Summary

This research report provides an overview of {topic}, synthesizing information from {len(findings)} sources. The findings reveal key insights into the topic's fundamentals, current state, and future directions.

## Key Findings

"""
    
    for i, finding in enumerate(findings[:3], 1):
        text = finding.get('text') or finding.get('content', '')
        report += f"""### {i}. {finding['title']}
{text[:300]}...

"""
    
    report += f"""
## Detailed Analysis

The research reveals several important themes:

1. **Fundamentals** - Core concepts and principles underlying {topic}
2. **Current Applications** - How {topic} is being applied in practice
3. **Challenges** - Common obstacles and considerations
4. **Future Directions** - Emerging trends and opportunities

## Conclusions & Recommendations

Based on this research, the following conclusions can be drawn:

- {topic} is a rapidly evolving field with significant implications
- Practitioners should stay informed about latest developments
- Further exploration of specific aspects is recommended

## Sources

"""
    
    for i, finding in enumerate(findings, 1):
        report += f"""[{i}] **{finding['title']}** - {finding['url']}

"""
    
    return report


# ============================================
# Research Agent Main
# ============================================

class ResearchAgent:
    """
    A research assistant agent that automates the research process.
    """
    
    def __init__(self, topic: str):
        self.topic = topic
        self.queries = expand_query(topic)
        self.sources = []
        self.findings = []
    
    def search_phase(self, show_progress: bool = True) -> List[Dict]:
        """
        Phase 1: Search for relevant sources.
        """
        if show_progress:
            print(f"\n📊 Research Phase 1: Searching for '{self.topic}'")
            print("-" * 50)
        
        all_results = []
        for i, query in enumerate(self.queries):
            if show_progress:
                print(f"  🔍 [{i+1}/{len(self.queries)}] Searching: {query}")
            
            results = search_web(query, num_results=3)
            all_results.extend(results)
            
            time.sleep(REQUEST_DELAY)
        
        # Remove duplicates by URL
        seen_urls = set()
        unique_results = []
        for result in all_results:
            if result['url'] not in seen_urls:
                seen_urls.add(result['url'])
                unique_results.append(result)
        
        self.sources = unique_results[:MAX_SEARCH_RESULTS]
        
        if show_progress:
            print(f"\n✅ Found {len(self.sources)} unique sources")
        
        return self.sources
    
    def read_phase(self, show_progress: bool = True) -> List[Dict]:
        """
        Phase 2: Read and extract content from sources.
        """
        if show_progress:
            print(f"\n📊 Research Phase 2: Reading sources")
            print("-" * 50)
        
        self.findings = []
        for i, source in enumerate(self.sources):
            if show_progress:
                print(f"  📄 [{i+1}/{len(self.sources)}] Reading: {source['title'][:50]}...")
            
            content = fetch_and_extract(source['url'])
            self.findings.append({
                **source,
                'content': content['text'],
                'summary': summarize_content(content['text'])
            })
            
            time.sleep(REQUEST_DELAY)
        
        if show_progress:
            print(f"\n✅ Read and analyzed {len(self.findings)} sources")
        
        return self.findings
    
    def synthesize_phase(self, show_progress: bool = True) -> str:
        """
        Phase 3: Synthesize findings into a report.
        """
        if show_progress:
            print(f"\n📊 Research Phase 3: Generating report")
            print("-" * 50)
            print("  📝 Compiling and formatting findings...")
        
        report = generate_report(self.topic, self.findings)
        
        if show_progress:
            print("  ✅ Report generation complete")
        
        return report
    
    def conduct_research(self) -> str:
        """
        Run the full research pipeline.
        
        Returns:
            Final research report
        """
        print("\n" + "=" * 60)
        print(f"📚 Starting Research: {self.topic}")
        print("=" * 60)
        
        self.search_phase()
        self.read_phase()
        report = self.synthesize_phase()
        
        print("\n" + "=" * 60)
        print("✅ Research Complete!")
        print("=" * 60)
        
        return report


# ============================================
# Interactive Research
# ============================================

def research_chat_loop():
    """Run an interactive research session."""
    
    print("=" * 60)
    print("📚 Research Assistant Agent - Chapter 5 Demo")
    print("=" * 60)
    print()
    print("I can conduct comprehensive research on any topic!")
    print()
    print("Examples:")
    print("  - AI ethics")
    print("  - Climate change technology")
    print("  - Machine learning best practices")
    print("  - Quantum computing developments")
    print()
    print("Type 'quit' to exit.")
    print()
    
    if not WEB_AVAILABLE:
        print("⚠️  Note: Running in DEMO mode (missing libraries)")
        print("    pip install requests beautifulsoup4 for real searches")
        print()
    
    while True:
        print()
        topic = input("What would you like to research? ")
        
        if topic.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        if not topic.strip():
            continue
        
        agent = ResearchAgent(topic)
        report = agent.conduct_research()
        
        print("\n" + "-" * 60)
        print("📋 RESEARCH REPORT")
        print("-" * 60)
        print(report)


# ============================================
# research_agent - The main function for this chapter
# ============================================

def research_agent(topic: str) -> str:
    """
    Research Assistant Agent - searches multiple sources and synthesizes.
    Combines DuckDuckGo + Wikipedia results into a summary.
    
    Args:
        topic: Topic to research
    
    Returns:
        Synthesized research report
    """
    print(f"🔍 Researching: {topic}", flush=True)
    
    agent = ResearchAgent(topic)
    report = agent.conduct_research()
    
    return f"📋 Research Report: {topic}\n\n{report}"


# ============================================
# Run
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
        result = research_agent(topic)
        print(result)
    else:
        research_chat_loop()
