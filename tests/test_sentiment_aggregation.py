from src.sentiment.pipeline import analyze_text


def test_analyze_text_returns_sentiment_structure():
    txt = "Bitcoin rally after approval causes surge"
    res = analyze_text(txt)
    assert "sentiment_score" in res
    assert "sentiment_label" in res
    assert "relevance_horizon" in res
