from typing import Dict, Any
from datetime import datetime, timedelta
from ..llm.client import get_client
import logging

logger = logging.getLogger(__name__)


LEXICON = {
    "hack": -0.8,
    "hackers": -0.8,
    "attack": -0.7,
    "regulation": -0.3,
    "approved": 0.4,
    "approval": 0.3,
    "surge": 0.6,
    "rally": 0.5,
    "drop": -0.5,
    "sell": -0.4,
    "buy": 0.3,
}


def rule_agent(text: str) -> Dict[str, Any]:
    score = 0.0
    matches = 0
    low = text.lower() if text else ""
    for k, v in LEXICON.items():
        if k in low:
            score += v
            matches += 1
    if matches:
        score = score / matches
    confidence = min(0.6, 0.2 + 0.1 * matches)
    return {"score": score, "confidence": confidence, "source": "lexicon"}


def ml_agent(text: str) -> Dict[str, Any]:
    # placeholder that slightly attenuates rule agent
    base = 0.0
    if text and len(text) < 40:
        base = 0.0
    confidence = 0.4
    return {"score": base, "confidence": confidence, "source": "ml_placeholder"}


def llm_judgement(text: str) -> Dict[str, Any]:
    client = get_client()
    resp = client.generate(f"Rate sentiment in [-1,1] with confidence for: {text}")
    # Mock parsing
    if resp.text.startswith("[MOCK-"):
        # Deterministic pseudo-score from length
        s = (len(text) % 21 - 10) / 10.0
        confidence = 0.5
        return {"score": max(-1.0, min(1.0, s)), "confidence": confidence, "source": "llm"}
    # fallback
    return {"score": 0.0, "confidence": 0.3, "source": "llm"}


def aggregate_scores(partials: list) -> Dict[str, Any]:
    # Weighted average by confidence
    total_w = 0.0
    total_s = 0.0
    for p in partials:
        w = p.get("confidence", 0.1)
        total_w += w
        total_s += p.get("score", 0.0) * w
    score = (total_s / total_w) if total_w > 0 else 0.0
    # derive label
    if score <= -0.6:
        label = "very_negative"
    elif score <= -0.2:
        label = "negative"
    elif score < 0.2:
        label = "neutral"
    elif score < 0.6:
        label = "positive"
    else:
        label = "very_positive"

    confidence = min(1.0, sum(p.get("confidence", 0.0) for p in partials) / max(1.0, len(partials)))

    half_life_hours = 24.0
    valid_until = datetime.utcnow() + timedelta(hours=half_life_hours * 3)

    return {
        "sentiment_score": float(score),
        "sentiment_label": label,
        "sentiment_confidence": float(confidence),
        "sentiment_model": "ensemble_v1",
        "relevance_horizon": {
            "half_life_hours": half_life_hours,
            "valid_until": valid_until.isoformat() + "Z",
        },
    }


def analyze_text(text: str) -> Dict[str, Any]:
    parts = []
    parts.append(rule_agent(text))
    parts.append(ml_agent(text))
    parts.append(llm_judgement(text))
    agg = aggregate_scores(parts)
    return agg
