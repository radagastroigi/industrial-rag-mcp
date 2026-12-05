from fastapi.responses import HTMLResponse
from ui import UI_HTML
import json
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel
from rag_engine import HybridRAGEngine

app = FastAPI(title="Industrial Hybrid RAG MCP Server", version="1.0.0")
rag = HybridRAGEngine()

MCP_TOOLS = [
    {
        "name": "search_engineering_docs",
        "description": "Hybrid BM25 + Vector RRF search over industrial equipment manuals and alarm codes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Natural language question or alarm code (e.g. E-402B)"},
                "top_k": {"type": "integer", "default": 3},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_equipment_spec",
        "description": "Fetch all SOPs and maintenance docs for an exact equipment code (e.g. API-618-COMP).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "equipment_code": {"type": "string"},
            },
            "required": ["equipment_code"],
        },
    },
]

class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict[str, Any] | None = None

@app.get("/", response_class=HTMLResponse)
def home():
    return UI_HTML

@app.get("/health")
def heatlh():
    return {"status": "ok", "protocol": "mcp-stateless-http", "spec": "2026-07-28"}



@app.post("/mcp")
def mcp_endpoint(req: JsonRpcRequest):
    if req.method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req.id,
            "result": {
                "protocolVersion": "2026-07-28",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "industrial-rag-mcp", "version": "1.0.0"},
            },
        }

    if req.method == "tools/list":
        return {"jsonrpc": "2.0", "id": req.id, "result": {"tools": MCP_TOOLS}}

    if req.method == "tools/call":
        params = req.params or {}
        tool_name = params.get("name")
        args = params.get("arguments", {})

        if tool_name == "search_engineering_docs":
            hits = rag.search(args.get("query", ""), top_k=int(args.get("top_k", 3)))
            return {
                "jsonrpc": "2.0",
                "id": req.id,
                "result": {"content": [{"type": "text", "text": json.dumps(hits, indent=2)}]},
            }

        if tool_name == "get_equipment_spec":
            hits = rag.get_by_equipment(args.get("equipment_code", ""))
            return {
                "jsonrpc": "2.0",
                "id": req.id,
                "result": {"content": [{"type": "text", "text": json.dumps(hits, indent=2)}]},
            }

        return {
            "jsonrpc": "2.0",
            "id": req.id,
            "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
        }

    return {
        "jsonrpc": "2.0",
        "id": req.id,
        "error": {"code": -32601, "message": f"Method not found: {req.method}"},
    }
