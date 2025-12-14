import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "mock")
        self.OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
        self.GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
        self.DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/news.db")


settings = Settings()
