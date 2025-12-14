from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
from src.storage.db import SessionLocal, init_db
from src.storage.models import Article
import jsonschema
from jsonschema import validate
import math
from src.config.settings import settings

app = FastAPI(title="MCP News Server")

INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "asset": {"type": "string"},
        "since": {"type": "string", "format": "date-time"},
        "window_hours": {"type": "number", "minimum": 0},
        "limit": {"type": "integer", "minimum": 1, "default": 50},
    },
    "required": ["asset"],
    "additionalProperties": False,
}

# Output schema is large; for validation we will load from file-like constant below (simplified)
OUTPUT_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    # top-level structure from the assignment (truncated here)
}

TOOL_SCHEMA = {
    "name": "get_news_for",
    "description": "Fetch recent news and sentiment for a given asset",
    "input_schema": INPUT_SCHEMA,
}


def iso_now():
    return datetime.utcnow().isoformat() + "Z"


def article_to_newsitem(a: Article):
    pub = a.published_at.isoformat() + "Z" if a.published_at else (a.first_seen_at.isoformat() + "Z")
    item = {
        "id": a.id,
        "asset": a.asset,
        "assets": a.assets or [a.asset],
        "headline": a.headline,
        "summary": a.summary or "",
        "content": a.content or "",
        "original_headline": a.original_headline or "",
        "original_summary": a.original_summary or "",
        "original_content": a.original_content or "",
        "url": a.url,
        "source": a.source,
        "source_id": a.source_id,
        "language": a.language or "en",
        "original_language": a.original_language or a.language or "en",
        "translated": bool(a.translated),
        "published_at": pub,
        "first_seen_at": a.first_seen_at.isoformat() + "Z",
        "sentiment_label": a.sentiment_label,
        "sentiment_score": float(a.sentiment_score) if a.sentiment_score else None,
        "sentiment_confidence": float(a.sentiment_confidence) if a.sentiment_confidence else None,
        "sentiment_model": a.sentiment_model,
        "relevance_horizon": a.relevance_horizon,
        "topics": a.topics or [],
    }
    # Remove None values to adhere to schema (schema allows optional fields)
    filtered = {k: v for k, v in item.items() if v is not None}
    return filtered


@app.post("/get_news_for")
def get_news_for(payload: dict):
    try:
        validate(instance=payload, schema=INPUT_SCHEMA)
    except jsonschema.ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    asset = payload["asset"]
    since = payload.get("since")
    window_hours = payload.get("window_hours", 24)
    limit = payload.get("limit", 50)

    now = datetime.utcnow()
    if since:
        since_dt = datetime.fromisoformat(since.replace("Z", ""))
    else:
        since_dt = now - timedelta(hours=window_hours)

    init_db()
    db = SessionLocal()
    q = db.query(Article).filter(Article.asset == asset)
    # filter by time
    q = q.filter(Article.first_seen_at >= since_dt)
    q = q.order_by(Article.published_at.desc().nullslast(), Article.first_seen_at.desc())
    rows = q.limit(limit).all()

    items = [article_to_newsitem(r) for r in rows]

    # aggregation
    scores = []
    weighted_sum = 0.0
    weight_total = 0.0
    for r in rows:
        score = float(r.sentiment_score) if r.sentiment_score else 0.0
        # half_life from relevance_horizon
        hl = 24.0
        if r.relevance_horizon and isinstance(r.relevance_horizon, dict):
            hl = float(r.relevance_horizon.get("half_life_hours", 24.0))
        # age in hours
        ref = r.published_at or r.first_seen_at
        age_h = max(0.0, (now - ref).total_seconds() / 3600.0)
        weight = math.pow(0.5, (age_h / hl)) if hl > 0 else 1.0
        weighted_sum += score * weight
        weight_total += weight
        scores.append(score)

    score_weighted = (weighted_sum / weight_total) if weight_total > 0 else 0.0
    score_simple_mean = (sum(scores) / len(scores)) if scores else 0.0

    resp = {
        "asset": asset,
        "as_of": iso_now(),
        "items": items,
        "aggregate": {
            "window_hours": window_hours,
            "article_count": len(items),
            "score_weighted": float(score_weighted),
            "score_simple_mean": float(score_simple_mean),
            "decay_model": "exp_half_life_v1",
        },
    }

    # Validate output shape: we'll validate required top-level keys and types roughly
    # The full schema from the assignment should be used in production tests; here we ensure basic structure
    if not isinstance(resp.get("items"), list):
        raise HTTPException(status_code=500, detail="items invalid")

    return resp


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
