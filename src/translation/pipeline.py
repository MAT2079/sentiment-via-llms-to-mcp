from langdetect import detect
from typing import Dict, Any
from ..llm.client import get_client
import logging

logger = logging.getLogger(__name__)


def detect_language(text: str) -> str:
    try:
        return detect(text) if text and text.strip() else "en"
    except Exception:
        return "en"


def orchestrator_build_context(asset: str) -> Dict[str, Any]:
    # For now simple context
    return {"domain": "crypto/finance", "asset": asset}


def translate_text(text: str, client=None) -> str:
    client = client or get_client()
    # In mock mode LLM will echo; otherwise would call provider
    resp = client.generate(f"Translate to English preserving tickers/numbers: {text}")
    # naive behavior: if mock just return original prefixed
    if resp.text.startswith("[MOCK-"):
        return f"[Translated] {text}"
    return resp.text


def process_translation(raw: Dict, asset: str) -> Dict:
    # raw contains title, snippet, content, language_guess
    client = get_client()
    text_for_lang = raw.get("title") or raw.get("snippet") or raw.get("content") or ""
    lang = raw.get("language_guess") or detect_language(text_for_lang)
    result = {
        "original_language": lang,
        "language": "en",
        "translated": False,
        "headline": raw.get("title"),
        "summary": raw.get("snippet"),
        "content": raw.get("content"),
        "original_headline": raw.get("title"),
        "original_summary": raw.get("snippet"),
        "original_content": raw.get("content"),
    }

    if lang != "en":
        ctx = orchestrator_build_context(asset)
        # T1: glossary extraction (placeholder)
        # T2/T3: translate headline/summary/body
        result["headline"] = translate_text(result["original_headline"] or "", client)
        result["summary"] = translate_text(result["original_summary"] or "", client)
        result["content"] = translate_text(result["original_content"] or "", client)
        result["translated"] = True
    else:
        result["translated"] = False
    return result
