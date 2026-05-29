from langchain.tools import tool
from duckduckgo_search import DDGS
from datetime import datetime
import math
import re
import urllib.request
import xml.etree.ElementTree as ET
import urllib.parse


def google_news_rss(query: str, max_results: int = 5) -> str:
    """Internal helper to fetch highly fresh articles via Google News RSS search."""
    try:
        encoded_query = urllib.parse.quote(query)
        url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            xml_data = response.read()
            
        root = ET.fromstring(xml_data)
        items = root.findall('.//item')
        if not items:
            return ""
            
        formatted = []
        for i, item in enumerate(items[:max_results], 1):
            title = item.find('title').text if item.find('title') is not None else 'No title'
            link = item.find('link').text if item.find('link') is not None else ''
            pub_date = item.find('pubDate').text if item.find('pubDate') is not None else ''
            source = item.find('source').text if item.find('source') is not None else ''
            
            formatted.append(
                f"[{i}] {title}\n"
                f"Published: {pub_date}\n"
                f"Source: {source}\n"
                f"URL: {link}\n"
            )
        return "\n".join(formatted)
    except Exception as e:
        return f"Google News RSS lookup error: {str(e)}"


@tool
def web_search(query: str) -> str:
    """Search the web for real-time information. Use this for facts, how-to questions, or anything that is not about current news/events."""
    try:
        results = []
        # Try multiple DDGS backends using a fresh instance for each, as re-using httpx sessions can raise errors
        for backend in ["bing", "html", "lite"]:
            try:
                with DDGS() as ddgs:
                    results = ddgs.text(query, backend=backend, max_results=5)
                    if results:
                        break
            except Exception:
                continue

        if not results:
            # Fall back to RSS news search if web search fails
            rss_results = google_news_rss(query, max_results=5)
            if rss_results:
                return rss_results
            return "No results found for this query."

        formatted = []
        for i, r in enumerate(results, 1):
            formatted.append(
                f"[{i}] {r.get('title', 'No title')}\n"
                f"URL: {r.get('href', '')}\n"
                f"Summary: {r.get('body', 'No summary')}\n"
            )
        return "\n".join(formatted)
    except Exception as e:
        # Final fallback to RSS
        rss_results = google_news_rss(query, max_results=5)
        if rss_results:
            return rss_results
        return f"Search failed: {str(e)}"


@tool
def news_search(query: str) -> str:
    """Search for the latest news and current events. Use this when the user asks about recent news, today's headlines, or what's happening right now."""
    # Use highly reliable Google News RSS as the primary engine for news search
    rss_res = google_news_rss(query, max_results=8)
    if rss_res:
        return rss_res
        
    # Fallback to DDGS news if RSS somehow fails
    try:
        with DDGS() as ddgs:
            results = ddgs.news(query, max_results=8)

        if not results:
            return "No news results found for this query."

        formatted = []
        for i, r in enumerate(results, 1):
            date_str = r.get("date", "")
            if "T" in date_str:
                date_str = date_str.split("T")[0]
            formatted.append(
                f"[{i}] {r.get('title', 'No title')} ({date_str})\n"
                f"Source: {r.get('source', 'Unknown')}\n"
                f"Summary: {r.get('body', 'No summary')}\n"
                f"URL: {r.get('url', '')}\n"
            )
        return "\n".join(formatted)
    except Exception as e:
        return f"News search failed: {str(e)}"


@tool
def calculator(expression: str) -> str:
    """Evaluate mathematical expressions safely. Supports +, -, *, /, **, sqrt, sin, cos, tan, log, pi, e.
    Examples: '2 ** 32', 'sqrt(144)', 'sin(pi/2)', 'log(100)'"""
    try:
        # Clean the expression
        expr = expression.strip()

        # Safe math namespace
        safe_ns = {
            "__builtins__": {},
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log,
            "log10": math.log10,
            "log2": math.log2,
            "exp": math.exp,
            "abs": abs,
            "round": round,
            "pi": math.pi,
            "e": math.e,
            "inf": math.inf,
            "floor": math.floor,
            "ceil": math.ceil,
            "pow": pow,
            "factorial": math.factorial,
        }

        # Validate - only allow safe characters
        if re.search(r'[a-zA-Z_]', expr):
            # Only allow known math functions and constants
            allowed_words = set(safe_ns.keys())
            found_words = set(re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', expr))
            disallowed = found_words - allowed_words
            if disallowed:
                return f"Error: Disallowed names in expression: {disallowed}"

        result = eval(expr, safe_ns)

        # Format result
        if isinstance(result, float):
            if result == int(result):
                return str(int(result))
            return f"{result:.10g}"
        return str(result)
    except ZeroDivisionError:
        return "Error: Division by zero"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


@tool
def get_current_datetime(timezone: str = "UTC") -> str:
    """Get the current date and time. Returns formatted date/time information."""
    now = datetime.now()
    utc_now = datetime.utcnow()
    return (
        f"Current local time: {now.strftime('%A, %B %d, %Y at %I:%M:%S %p')}\n"
        f"Current UTC time: {utc_now.strftime('%A, %B %d, %Y at %I:%M:%S %p UTC')}\n"
        f"Unix timestamp: {int(now.timestamp())}\n"
        f"ISO format: {now.isoformat()}"
    )


# Export all tools as a list
ALL_TOOLS = [web_search, news_search, calculator, get_current_datetime]
