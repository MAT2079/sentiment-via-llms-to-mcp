from typing import List, Dict, Optional
from datetime import datetime
import hashlib
import logging

logger = logging.getLogger(__name__)


def build_stable_id(url: str, title: Optional[str], published_at: Optional[str]) -> str:
    key = (url or "") + "|" + (published_at or "")
    if not published_at:
        key = (url or "") + "|" + (title or "")
    h = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return h


def search_ddg(query: str, max_results: int = 10) -> List[Dict]:
    """Search DDG and return list of dicts with keys: title, snippet, url, published_at
    Uses the `duckduckgo_search.ddg` helper.
    """
    try:
        from duckduckgo_search import ddg

        results = ddg(query, region="wt-wt", safesearch="Off", time=None, max_results=max_results)
    except Exception:
        logger.warning("duckduckgo_search not available; returning empty results")
        return []
    out = []
    if not results:
        return out
    for r in results:
        title = r.get("title")
        snippet = r.get("body") or r.get("snippet")
        url = r.get("href") or r.get("url")
        published = r.get("date")
        out.append({"title": title, "snippet": snippet, "url": url, "published_at": published})
    return out
