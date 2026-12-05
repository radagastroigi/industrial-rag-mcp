from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_hybrid_rag_ranks_exact_alarm_first():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "search_engineering_docs",
            "arguments": {"query": "compressor alarm E-402B overheating", "top_k": 2},
        },
    }
    r = client.post("/mcp", json=payload)
    assert r.status_code == 200
    assert "DOC-001" in r.json()["result"]["content"][0]["text"]