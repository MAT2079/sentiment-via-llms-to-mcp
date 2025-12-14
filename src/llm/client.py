from typing import Any, Dict, Optional
from dataclasses import dataclass
from ..config.settings import settings
import time
import json


@dataclass
class LLMResponse:
    text: str
    structured: Optional[Dict[str, Any]] = None


class LLMClient:
    """
    Provider-agnostic LLM client. Supports 'openai', 'google', and 'mock'.
    """

    def __init__(self, provider: str = None):
        self.provider = provider or settings.LLM_PROVIDER or "mock"

    def generate(self, prompt: str, model: Optional[str] = None, temperature: float = 0.0, json_schema: Optional[Dict] = None) -> LLMResponse:
        # Mock behavior when provider is 'mock' or when keys missing
        if self.provider == "mock" or (self.provider == "openai" and not settings.OPENAI_API_KEY) or (self.provider == "google" and not settings.GOOGLE_API_KEY):
            # deterministic placeholder: echo with predictable modification
            text = f"[MOCK-{int(time.time())%10000}] {prompt[:400]}"
            structured = None
            if json_schema:
                # attempt to produce minimal structured output according to schema keys if possible
                structured = {"mock": True}
            return LLMResponse(text=text, structured=structured)

        # Minimal provider stubs: real integration can be added later
        if self.provider == "openai":
            try:
                import openai

                openai.api_key = settings.OPENAI_API_KEY
                resp = openai.ChatCompletion.create(model=model or "gpt-4o-mini", messages=[{"role":"user","content":prompt}], temperature=temperature)
                text = resp.choices[0].message.content
                return LLMResponse(text=text)
            except Exception as e:
                return LLMResponse(text=f"[OPENAI-ERROR] {e}")

        if self.provider == "google":
            # Placeholder: in realistic setup use google.generativeai
            return LLMResponse(text="[GOOGLE-PLACEHOLDER] result")

        return LLMResponse(text="[UNKNOWN PROVIDER]")


def get_client() -> LLMClient:
    return LLMClient()
