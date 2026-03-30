import os
import re
from typing import List, Dict, Any, Tuple

import requests

from secrets_loader import load_secrets_if_present, require_serpapi_key


def serpapi_search(query: str, location: str = "Toronto, Ontario, Canada", num: int = 8) -> List[Dict[str, Any]]:
    """
    Simple web search using SerpApi Google Search.
    Returns 'organic_results' (top results).
    """
    load_secrets_if_present()
    require_serpapi_key()

    params = {
        "engine": "google",
        "q": query,
        "api_key": os.getenv("SERPAPI_API_KEY"),
        "num": num,
        "hl": "en",
        "gl": "ca",
        "location": location,
    }

    r = requests.get("https://serpapi.com/search.json", params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get("organic_results", []) or []


def infer_stock_status(text: str) -> str:
    t = (text or "").lower()
    if any(x in t for x in ["out of stock", "sold out", "unavailable"]):
        return "out of stock"
    if any(x in t for x in ["in stock", "available now", "available", "ships today"]):
        return "in stock"
    if any(x in t for x in ["preorder", "pre-order", "backorder", "back-order", "coming soon"]):
        return "preorder/backorder"
    return "unknown"


def format_results(results: List[Dict[str, Any]], max_items: int = 6) -> Tuple[str, List[Tuple[str, str]]]:
    """
    Returns:
      - a summarized bullet text (NOT verbatim)
      - a list of (title, link) sources
    """
    sources: List[Tuple[str, str]] = []
    lines: List[str] = []

    for r in results[:max_items]:
        title = r.get("title", "Untitled")
        link = r.get("link", "")
        snippet = r.get("snippet", "") or ""
        status = infer_stock_status(title + " " + snippet)

        # light rewrite: don't copy snippet verbatim, just use status + source label
        host = ""
        try:
            host = re.sub(r"^www\.", "", link.split("/")[2])
        except Exception:
            host = "source"

        lines.append(f"- {host}: **{status}** (check listing/details)")
        if title and link:
            sources.append((title, link))

    if not lines:
        return "No usable results found.", []

    summary = "Here’s a quick web snapshot:\n" + "\n".join(lines)
    return summary, sources


def search_rtx_5090_stock(region: str = "Canada") -> str:
    """
    Convenience wrapper: RTX 5090 availability.
    """
    q = f"RTX 5090 in stock {region}"
    results = serpapi_search(q)
    summary, sources = format_results(results)

    out = [f"RTX 5090 stock check ({region})", summary, "", "Sources:"]
    for (t, u) in sources:
        out.append(f"- {t}\n  {u}")
    return "\n".join(out)


def search_any(query: str) -> str:
    results = serpapi_search(query)
    summary, sources = format_results(results)

    out = [f"Web search summary for: {query}", summary, "", "Sources:"]
    for (t, u) in sources:
        out.append(f"- {t}\n  {u}")
    return "\n".join(out)