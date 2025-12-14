import argparse
from src.ingestion.ddg_fetcher import search_ddg, build_stable_id
from src.storage.db import SessionLocal, init_db
from src.storage.models import RawArticle, Article, RawStatus
from src.translation.pipeline import process_translation
from src.sentiment.pipeline import analyze_text
from datetime import datetime
from urllib.parse import urlparse
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingest")


def domain_from_url(url: str) -> str:
    try:
        p = urlparse(url)
        return p.netloc
    except Exception:
        return url


def run_ingest(asset: str, name: str, aliases: list, window_hours: int, limit: int):
    init_db()
    q_parts = [asset, name] + (aliases or [])
    queries = [" ".join(q_parts), asset + " news", name + " news"]

    db = SessionLocal()
    fetched = 0
    deduped = 0
    stored = 0

    for q in queries:
        results = search_ddg(q, max_results=limit)
        for r in results:
            fetched += 1
            stable_id = build_stable_id(r.get("url"), r.get("title"), r.get("published_at"))
            existing = db.query(RawArticle).filter(RawArticle.stable_id == stable_id).first()
            if existing:
                deduped += 1
                continue
            src = domain_from_url(r.get("url") or "")
            raw = RawArticle(
                stable_id=stable_id,
                url=r.get("url") or "",
                title=r.get("title"),
                snippet=r.get("snippet"),
                content=None,
                source=src,
                source_id=src,
                language_guess=None,
                status=RawStatus.raw_only,
            )
            db.add(raw)
            db.commit()
            db.refresh(raw)
            stored += 1

            # Process translation
            raw_map = {"title": raw.title, "snippet": raw.snippet, "content": raw.content}
            trans = process_translation(raw_map, asset)

            # Sentiment on combined text
            text_for_sent = (trans.get("headline") or "") + "\n" + (trans.get("summary") or "")
            sent = analyze_text(text_for_sent)

            # Build Article (canonical)
            art = Article(
                id=stable_id,
                asset=asset,
                assets=[asset],
                headline=trans.get("headline") or "",
                summary=trans.get("summary"),
                content=trans.get("content"),
                original_headline=trans.get("original_headline"),
                original_summary=trans.get("original_summary"),
                original_content=trans.get("original_content"),
                url=raw.url,
                source=raw.source,
                source_id=raw.source_id,
                language=trans.get("language"),
                original_language=trans.get("original_language"),
                translated=trans.get("translated", False),
                published_at=None,
                first_seen_at=datetime.utcnow(),
                sentiment_label=sent.get("sentiment_label"),
                sentiment_score=str(sent.get("sentiment_score")),
                sentiment_confidence=str(sent.get("sentiment_confidence")),
                sentiment_model=sent.get("sentiment_model"),
                relevance_horizon=sent.get("relevance_horizon"),
                topics=[],
            )
            db.add(art)
            # Update raw status
            raw.status = RawStatus.sentiment_done
            db.commit()

    logger.info(f"fetched={fetched} deduped={deduped} stored={stored}")
    db.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--aliases", default="", help="comma separated aliases")
    parser.add_argument("--window_hours", type=int, default=24)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    aliases = [a.strip() for a in args.aliases.split(",") if a.strip()]
    run_ingest(args.asset, args.name, aliases, args.window_hours, args.limit)


if __name__ == "__main__":
    main()
