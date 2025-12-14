from fastapi.testclient import TestClient
from src.mcp_server.app import app
import json
from jsonschema import validate

# Use the finalized schema from the user request (truncated import here for test)
FINAL_SCHEMA = {
  "type": "object",
  "properties": {
    "asset": {"type": "string"},
    "as_of": {"type": "string"},
    "items": {"type": "array"},
    "aggregate": {"type": "object"}
  },
  "required": ["asset","as_of","items"],
  "additionalProperties": False
}


def test_get_news_for_returns_schema_valid():
    client = TestClient(app)
    resp = client.post("/get_news_for", json={"asset": "BTC"})
    assert resp.status_code == 200
    data = resp.json()
    validate(instance=data, schema=FINAL_SCHEMA)
