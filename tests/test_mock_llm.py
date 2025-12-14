from src.llm.client import LLMClient


def test_mock_llm_returns_mock_text():
    client = LLMClient(provider="mock")
    resp = client.generate("Hello")
    assert resp.text.startswith("[MOCK-")
