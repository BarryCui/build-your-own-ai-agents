"""
Chapter 3: Browser Automation Agent
====================================

An AI agent that can browse the web, search for information,
and extract content from websites.

This chapter covers:
- Making HTTP requests with proper headers
- Parsing HTML with BeautifulSoup
- Searching the web programmatically
- Extracting structured data from web pages

Note: This is a simplified implementation. For production use,
consider using Selenium for JavaScript-heavy sites.

Usage:
    python code.py

Requirements:
    pip install requests beautifulsoup4

Environment Variables:
    OPENAI_API_KEY - Your OpenAI API key (optional, for smart parsing)
"""

import os
import re
import json
import time
import urllib.parse
from datetime import datetime
from typing import List, Dict, Optional

# Try to import optional dependencies
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("Warning: 'requests' not installed. pip install requests")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("Warning: 'beautifulsoup4' not installed. pip install beautifulsoup4")

# OpenAI for smart content parsing
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# ============================================
# Configuration
# ============================================

# Browser headers to mimic a real browser
BROWSER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

# Rate limiting - wait between requests
REQUEST_DELAY = 2.0  # seconds

# API keys
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY != "YOUR_API_KEY_HERE" and OPENAI_AVAILABLE else None

# ============================================
# Web Search Functions
# ============================================

def search_google(query: str, num_results: int = 5) -> List[Dict[str, str]]:
    """
    Search Google and return top results.
    
    Args:
        query: The search query
        num_results: Number of results to return (max 10)
    
    Returns:
        List of dicts with 'title', 'url', and 'snippet'
    
    Note: This uses DuckDuckGo (more accessible). For Google,
    you'd typically use their Custom Search API.
    """
    # Use DuckDuckGo HTML (no API key needed for basic use)
    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://duckduckgo.com/html/?q={encoded_query}"
    
    results = []
    
    if not REQUESTS_AVAILABLE:
        return get_mock_search_results(query)
    
    try:
        response = requests.get(url, headers=BROWSER_HEADERS, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find result links and snippets
        for result in soup.select('.result')[:num_results]:
            title_elem = result.select_one('.result__title')
            snippet_elem = result.select_one('.result__snippet')
            link_elem = result.select_one('.result__a')
            
            if title_elem and link_elem:
                results.append({
                    'title': title_elem.get_text(strip=True),
                    'url': link_elem.get('href', ''),
                    'snippet': snippet_elem.get_text(strip=True) if snippet_elem else ''
                })
        
        return results
    
    except Exception as e:
        print(f"Search error: {e}")
        return get_mock_search_results(query)


def get_mock_search_results(query: str) -> List[Dict[str, str]]:
    """
    Return mock search results when no API/internet available.
    """
    return [
        {
            'title': f'Result 1 for "{query}" - Example Site',
            'url': 'https://example.com/article-1',
            'snippet': f'Lorem ipsum dolor sit amet, consectetur adipiscing elit. This is a mock result for: {query}'
        },
        {
            'title': f'Latest News About {query}',
            'url': 'https://example.com/news-2',
            'snippet': 'Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.'
        },
        {
            'title': f'{query.title()} - Wikipedia',
            'url': 'https://en.wikipedia.org/wiki/Artificial_intelligence',
            'snippet': 'Artificial intelligence (AI) is the intelligence of machines or software.'
        }
    ]


# ============================================
# Web Page Fetching
# ============================================

def fetch_page(url: str) -> Optional[str]:
    """
    Fetch the content of a web page.
    
    Args:
        url: The URL to fetch
    
    Returns:
        HTML content as string, or None on error
    """
    if not REQUESTS_AVAILABLE:
        return get_mock_page_content(url)
    
    try:
        response = requests.get(url, headers=BROWSER_HEADERS, timeout=15)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def extract_page_content(html: str, url: str) -> Dict:
    """
    Extract meaningful content from HTML.
    
    Args:
        html: Raw HTML string
        url: Source URL (for reference)
    
    Returns:
        Dict with 'title', 'text', 'links', and 'images'
    """
    if not BS4_AVAILABLE or not html:
        return get_mock_page_content_dict(url)
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Remove script, style, and nav elements
    for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
        element.decompose()
    
    # Get title
    title = soup.title.string if soup.title else 'Untitled'
    
    # Get main text content
    main_content = soup.find('main') or soup.find('article') or soup.find('body')
    if main_content:
        text = main_content.get_text(separator='\n', strip=True)
        # Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
    else:
        text = ''
    
    # Get links
    links = []
    for a in soup.find_all('a', href=True)[:20]:
        href = a['href']
        # Skip anchors and javascript
        if href.startswith('http') and not href.startswith(url):
            links.append({
                'text': a.get_text(strip=True)[:50],
                'url': href
            })
    
    # Get images
    images = []
    for img in soup.find_all('img', src=True)[:10]:
        src = img['src']
        if src.startswith('http'):
            images.append(src)
    
    return {
        'title': title.strip(),
        'text': text[:2000],  # Limit text length
        'links': links,
        'images': images,
        'url': url
    }


# ============================================
# Mock Data (When Libraries Not Available)
# ============================================

def get_mock_page_content(url: str) -> str:
    """Return mock HTML when libraries not available."""
    return f"""
    <html><head><title>Mock Page for {url}</title></head>
    <body><h1>Mock Content</h1>
    <p>This is mock content for demonstration purposes.</p>
    </body></html>
    """


def get_mock_page_content_dict(url: str) -> Dict:
    """Return mock content dict."""
    return {
        'title': f'Mock Page - {url}',
        'text': 'This is mock page content for demonstration. In production, this would contain actual extracted text from the web page.',
        'links': [
            {'text': 'Related Article 1', 'url': 'https://example.com/1'},
            {'text': 'Related Article 2', 'url': 'https://example.com/2'}
        ],
        'images': [],
        'url': url
    }


# ============================================
# Browser Agent Implementation
# ============================================

def browse_page(url: str) -> str:
    """
    Browse a URL and extract its content.
    
    Args:
        url: The URL to browse
    
    Returns:
        Formatted string with page content
    """
    print(f"\n🌐 Navigating to: {url}")
    
    start_time = time.time()
    html = fetch_page(url)
    load_time = time.time() - start_time
    
    if not html:
        return f"❌ Failed to load page: {url}"
    
    content = extract_page_content(html, url)
    
    result = f"""✅ Page loaded in {load_time:.2f}s

📰 **Title**: {content['title']}

📄 **Content Preview**:
{content['text'][:500]}...

🔗 **Links Found**: {len(content['links'])}
"""
    
    if content['links'][:3]:
        result += "\nTop links:\n"
        for link in content['links'][:3]:
            result += f"  • {link['text']}: {link['url']}\n"
    
    return result


def search_and_browse(query: str) -> str:
    """
    Search the web and return top results with content.
    
    Args:
        query: The search query
    
    Returns:
        Formatted search results
    """
    print(f"\n🔍 Searching for: {query}")
    
    results = search_google(query, num_results=5)
    
    if not results:
        return "No results found."
    
    output = f"""📊 **Search Results for "{query}"**

"""
    
    for i, result in enumerate(results, 1):
        output += f"""
**{i}. {result['title']}**
   🔗 {result['url']}
   💬 {result['snippet'][:150]}...
"""
    
    # Try to fetch the first result
    if results and results[0]['url']:
        output += "\n" + "="*50 + "\n\n"
        content = browse_page(results[0]['url'])
        output += content
    
    return output


# ============================================
# AI-Enhanced Content Analysis
# ============================================

def summarize_with_ai(content: str, focus: str = "") -> str:
    """
    Use OpenAI to summarize and analyze web content.
    
    Args:
        content: The text content to analyze
        focus: Optional focus area for the summary
    
    Returns:
        AI-generated summary
    """
    if not openai_client:
        return content[:500] + "..."
    
    prompt = f"""Analyze the following web page content{f" focusing on {focus}" if focus else ""}.

Content:
{content[:3000]}

Provide a clear, concise summary highlighting the key points."""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that summarizes web content clearly."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.5
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI analysis failed: {e}"


# ============================================
# Interactive Browser
# ============================================

def browser_chat_loop():
    """Run an interactive browser agent in the terminal."""
    
    print("=" * 60)
    print("🌐 Browser Automation Agent - Chapter 3 Demo")
    print("=" * 60)
    print()
    print("I can search the web and browse pages for you!")
    print()
    print("Commands:")
    print("  - Type a question to search and browse")
    print("  - Type 'browse <url>' to visit a specific page")
    print("  - Type 'quit' to exit")
    print()
    
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE:
        print("⚠️  Note: Running in DEMO mode (missing libraries)")
        print("    Run: pip install requests beautifulsoup4")
        print()
    
    while True:
        print()
        user_input = input("You: ")
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        if not user_input.strip():
            continue
        
        # Check for browse command
        if user_input.lower().startswith('browse '):
            url = user_input[7:].strip()
            if not url.startswith('http'):
                url = 'https://' + url
            result = browse_page(url)
            print(f"\n🤖:\n{result}")
            continue
        
        # Regular search
        result = search_and_browse(user_input)
        print(f"\n🤖:\n{result}")
        
        # Rate limiting
        time.sleep(REQUEST_DELAY)


# ============================================
# browser_agent - The main function for this chapter
# ============================================

def browser_agent(url: str) -> str:
    """
    Browser Automation Agent - fetches and scrapes web pages.
    Uses requests + BeautifulSoup to extract content.
    
    Args:
        url: URL to fetch and scrape
    
    Returns:
        Scraped content from the page
    """
    print(f"🌐 Fetching: {url}", flush=True)
    
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE:
        # Demo mode - return mock content
        return get_mock_page_content(url)
    
    try:
        html = fetch_page(url)
        if not html:
            return f"❌ Failed to fetch: {url}"
        
        content = extract_page_content(html, url)
        
        result = f"""✅ Page loaded: {url}

📰 Title: {content['title']}

📄 Content (first 800 chars):
{content['text'][:800]}

🔗 Links found: {len(content['links'])}
"""
        return result
    except Exception as e:
        return f"Error: {e}"


# ============================================
# Run
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
        result = browser_agent(url)
        print(result)
    else:
        browser_chat_loop()
