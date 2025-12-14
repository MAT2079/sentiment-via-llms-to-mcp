from src.ingestion.ddg_fetcher import build_stable_id


def test_stable_id_same_for_same_inputs():
    id1 = build_stable_id("https://example.com/a", "Title", "2020-01-01T00:00:00Z")
    id2 = build_stable_id("https://example.com/a", "Title", "2020-01-01T00:00:00Z")
    assert id1 == id2


def test_stable_id_diff_when_title_diff():
    id1 = build_stable_id("https://example.com/a", "Title A", None)
    id2 = build_stable_id("https://example.com/a", "Title B", None)
    assert id1 != id2
