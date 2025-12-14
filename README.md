Multilingual News -> Sentiment subsystem

This repository implements a two-loop system:

- Loop 1: Ingest news from DuckDuckGo Search (DDGS), deduplicate, translate (LLM-powered), compute sentiment (ensemble), and store canonical articles in SQLite.
- Loop 2: MCP-like FastAPI server exposing `get_news_for` tool matching the provided JSON schema.

Usage (local):

1. Create virtualenv and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set keys or leave as `mock`.

3. Run ingestion (example):

```powershell
python -m scripts.ingest --asset BTC --name Bitcoin --window_hours 24
```

4. Start MCP server:

```powershell
python -m src.mcp_server.app
```

Run tests:

```powershell
pytest -q
```

Docker: see `docker/` for Dockerfile and compose.
