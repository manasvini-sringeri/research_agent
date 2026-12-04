"""
Research Tools — web search, Wikipedia, ArXiv, and URL scraping
"""
import requests
from bs4 import BeautifulSoup
import wikipedia
import arxiv
import trafilatura
from config import Config

try:
    from duckduckgo_search import DDGS
    _DDGS_AVAILABLE = True
except (ImportError, OSError):
    _DDGS_AVAILABLE = False


# ---------------------------------------------------------------------------
# DuckDuckGo Web Search
# ---------------------------------------------------------------------------
def web_search(query: str, max_results: int = None) -> list:
    """Search the web using DuckDuckGo and return structured results."""
    max_results = max_results or Config.MAX_SEARCH_RESULTS
    results = []
    if not _DDGS_AVAILABLE:
        encoded_q = requests.utils.quote(query)
        results.append({
            "title": "DuckDuckGo unavailable in this environment",
            "url": f"https://duckduckgo.com/?q={encoded_q}",
            "snippet": (
                "DuckDuckGo search is blocked by Application Control policy. "
                "Wikipedia and ArXiv sources are still active. "
                f"Manual search: https://duckduckgo.com/?q={encoded_q}"
            ),
            "source": "web",
        })
        return results
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                    "source": "web",
                })
    except Exception as e:
        results.append({"title": "Search Error", "url": "", "snippet": str(e), "source": "web"})
    return results


# ---------------------------------------------------------------------------
# Wikipedia Search
# ---------------------------------------------------------------------------
def wikipedia_search(query: str, sentences: int = 10) -> dict:
    """Fetch a Wikipedia summary for the query."""
    try:
        wikipedia.set_lang("en")
        page = wikipedia.page(query, auto_suggest=True)
        return {
            "title": page.title,
            "url": page.url,
            "summary": wikipedia.summary(query, sentences=sentences),
            "content": page.content[:8000],
            "source": "wikipedia",
        }
    except wikipedia.exceptions.DisambiguationError as e:
        # Try the first option
        try:
            page = wikipedia.page(e.options[0])
            return {
                "title": page.title,
                "url": page.url,
                "summary": wikipedia.summary(e.options[0], sentences=sentences),
                "content": page.content[:8000],
                "source": "wikipedia",
            }
        except Exception:
            return {"title": "Not Found", "url": "", "summary": "", "content": "", "source": "wikipedia"}
    except Exception as e:
        return {"title": "Error", "url": "", "summary": str(e), "content": "", "source": "wikipedia"}


# ---------------------------------------------------------------------------
# ArXiv Academic Papers
# ---------------------------------------------------------------------------
def arxiv_search(query: str, max_results: int = None) -> list:
    """Search ArXiv for academic papers."""
    max_results = max_results or Config.MAX_SEARCH_RESULTS
    results = []
    try:
        search = arxiv.Search(query=query, max_results=max_results, sort_by=arxiv.SortCriterion.Relevance)
        for paper in search.results():
            results.append({
                "title": paper.title,
                "url": paper.entry_id,
                "authors": [a.name for a in paper.authors],
                "published": str(paper.published.date()),
                "summary": paper.summary,
                "categories": paper.categories,
                "pdf_url": paper.pdf_url,
                "source": "arxiv",
            })
    except Exception as e:
        results.append({"title": "ArXiv Error", "url": "", "summary": str(e), "source": "arxiv"})
    return results


# ---------------------------------------------------------------------------
# URL Content Extractor
# ---------------------------------------------------------------------------
def extract_url_content(url: str) -> dict:
    """Fetch and extract clean text content from a URL."""
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            text = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
            if text:
                return {"url": url, "content": text[:8000], "success": True}
        # Fallback to BeautifulSoup
        resp = requests.get(url, timeout=15, headers={"User-Agent": "ResearchAgent/1.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return {"url": url, "content": text[:8000], "success": True}
    except Exception as e:
        return {"url": url, "content": "", "error": str(e), "success": False}


# ---------------------------------------------------------------------------
# Combined Research Fetch
# ---------------------------------------------------------------------------
def research_fetch(query: str) -> dict:
    """
    Run all research sources in parallel-ish fashion and return consolidated results.
    """
    web_results = web_search(query)
    wiki_result = wikipedia_search(query)
    arxiv_results = arxiv_search(query, max_results=3)

    return {
        "web": web_results,
        "wikipedia": wiki_result,
        "arxiv": arxiv_results,
        "query": query,
        "total_sources": len(web_results) + (1 if wiki_result.get("summary") else 0) + len(arxiv_results),
    }
