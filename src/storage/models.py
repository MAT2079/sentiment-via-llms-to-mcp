from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON, Enum, Index
from sqlalchemy.sql import func
from .db import Base
import enum
from datetime import datetime


class RawStatus(str, enum.Enum):
    raw_only = "raw_only"
    translated_done = "translated_done"
    sentiment_done = "sentiment_done"
    failed = "failed"


class RawArticle(Base):
    __tablename__ = "raw_articles"

    id = Column(Integer, primary_key=True, index=True)
    stable_id = Column(String, unique=True, index=True, nullable=False)
    url = Column(String, nullable=False)
    title = Column(String, nullable=True)
    snippet = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    source = Column(String, nullable=True)
    source_id = Column(String, nullable=True)
    language_guess = Column(String(8), nullable=True)
    status = Column(Enum(RawStatus), default=RawStatus.raw_only)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())
    first_seen_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)


class Article(Base):
    __tablename__ = "articles"

    id = Column(String, primary_key=True, index=True)
    asset = Column(String, index=True)
    assets = Column(JSON, nullable=True)
    headline = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    original_headline = Column(Text, nullable=True)
    original_summary = Column(Text, nullable=True)
    original_content = Column(Text, nullable=True)
    url = Column(String, nullable=False)
    source = Column(String, nullable=True)
    source_id = Column(String, nullable=True)
    language = Column(String(8), nullable=True)
    original_language = Column(String(8), nullable=True)
    translated = Column(Boolean, default=False)
    published_at = Column(DateTime(timezone=True), nullable=True)
    first_seen_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    sentiment_label = Column(String, nullable=True)
    sentiment_score = Column(String, nullable=True)
    sentiment_confidence = Column(String, nullable=True)
    sentiment_model = Column(String, nullable=True)
    relevance_horizon = Column(JSON, nullable=True)
    topics = Column(JSON, nullable=True)


Index("ix_asset_published", Article.asset, Article.published_at)
Index("ix_first_seen_at", Article.first_seen_at)
