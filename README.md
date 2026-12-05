# Industrial Hybrid RAG + Stateless MCP Server

Production-ready Python microservice exposing a **Hybrid RAG** retriever (**BM25 + Dense Vector Cosine + Reciprocal Rank Fusion**) over a **Stateless Streamable HTTP MCP Server** (JSON-RPC 2.0, `2026-07-28` spec).

## Why Hybrid RAG?
In industrial & energy operations, pure vector search misses exact alarm codes (`E-402B`, `VIB-901`) and equipment IDs (`API-618-COMP`), while pure keyword search misses semantic phrasing (*"compressor overheating"*). Combining both with RRF (`1/(60+rank_bm25) + 1/(60+rank_vec)`) fixes both failure modes.

## Architecture & Stack
- **API & Protocol:** FastAPI + Stateless Streamable HTTP MCP (`POST /mcp`)
- **Retrieval:** `rank-bm25` + NumPy Cosine Similarity + RRF
- **Packaging & CI/CD:** `uv`, Docker (layer-cached builds), GitHub Actions (`pytest` + `docker build`), Render Cloud CD

## Quick Test
```bash
curl -X POST https://<YOUR-RENDER-URL>/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_engineering_docs","arguments":{"query":"compressor alarm E-402B overheating","top_k":2}}}'