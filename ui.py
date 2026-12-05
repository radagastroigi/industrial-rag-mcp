UI_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Industrial Hybrid RAG + MCP Explorer</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-[#09090B] text-[#F4F4F5] min-h-screen font-sans antialiased">
  <div class="max-w-5xl mx-auto px-5 py-10 space-y-6">
    <header class="flex flex-wrap items-center justify-between gap-4 border-b border-zinc-800 pb-5">
      <div>
        <div class="flex items-center gap-2">
          <span class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-amber-500/15 text-amber-400 border border-amber-500/30">Stateless MCP 2026-07-28</span>
          <span id="health-badge" class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-zinc-800 text-zinc-400">Checking /health...</span>
        </div>
        <h1 class="text-2xl sm:text-3xl font-bold mt-2 tracking-tight">Industrial Hybrid RAG &amp; MCP Server</h1>
        <p class="text-xs sm:text-sm text-zinc-400 mt-1">BM25 Sparse + Dense Vector Cosine fused with Reciprocal Rank Fusion (RRF) over JSON-RPC 2.0 <code class="text-amber-400">POST /mcp</code>.</p>
      </div>
      <div class="flex gap-2 text-xs">
        <a href="/docs" class="px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-700 hover:border-amber-400">Swagger /docs</a>
        <a href="https://github.com/radagastroigi/industrial-rag-mcp" target="_blank" class="px-3 py-2 rounded-lg bg-amber-500 text-zinc-950 font-semibold hover:bg-amber-400">GitHub Repo &nearr;</a>
      </div>
    </header>

    <section class="bg-zinc-900/70 border border-zinc-800 rounded-2xl p-5 space-y-4">
      <div class="flex flex-col sm:flex-row gap-2.5">
        <input id="query-input" type="text" value="compressor alarm E-402B overheating"
          placeholder="Ask an industrial ops question or exact alarm code..."
          class="flex-1 bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-amber-400" />
        <button id="search-btn" class="px-5 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-zinc-950 font-bold text-sm">Run Hybrid MCP Search</button>
      </div>
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <span class="text-zinc-500">Quick tests:</span>
        <button class="preset px-2.5 py-1 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300" data-q="compressor alarm E-402B overheating">Alarm E-402B</button>
        <button class="preset px-2.5 py-1 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300" data-q="amine contactor foaming delta-P">Amine Foaming</button>
        <button class="preset px-2.5 py-1 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300" data-q="data center generator vibration VIB-901">Vibration VIB-901</button>
        <button class="preset px-2.5 py-1 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300" data-q="API-618 4000 hour overhaul">API-618 Overhaul</button>
        <button id="list-tools-btn" class="ml-auto px-3 py-1 rounded-lg border border-amber-500/40 text-amber-400 hover:bg-amber-500/10">Inspect tools/list</button>
      </div>
    </section>

    <section id="results" class="space-y-3"></section>

    <details class="bg-zinc-900/60 border border-zinc-800 rounded-xl p-4">
      <summary class="cursor-pointer text-xs font-semibold text-amber-400">Live JSON-RPC 2.0 Wire Inspector (POST /mcp)</summary>
      <div class="grid sm:grid-cols-2 gap-3 mt-3 text-[11px] font-mono">
        <pre id="raw-req" class="bg-zinc-950 p-3 rounded-lg overflow-x-auto text-zinc-300 border border-zinc-800"></pre>
        <pre id="raw-res" class="bg-zinc-950 p-3 rounded-lg overflow-x-auto text-emerald-300 border border-zinc-800"></pre>
      </div>
    </details>
  </div>

  <script>
    async function checkHealth() {
      try {
        const r = await fetch('/health');
        const d = await r.json();
        const el = document.getElementById('health-badge');
        el.textContent = 'LIVE • ' + d.status.toUpperCase();
        el.className = 'px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30';
      } catch {}
    }

    async function callMcp(payload) {
      document.getElementById('raw-req').textContent = JSON.stringify(payload, null, 2);
      const r = await fetch('/mcp', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
      const data = await r.json();
      document.getElementById('raw-res').textContent = JSON.stringify(data, null, 2);
      return data;
    }

    async function runSearch() {
      const q = document.getElementById('query-input').value.trim();
      if (!q) return;
      const box = document.getElementById('results');
      box.innerHTML = '<div class="text-xs text-zinc-400">Running BM25 + Vector Cosine + RRF...</div>';
      const data = await callMcp({
        jsonrpc: '2.0', id: Date.now(), method: 'tools/call',
        params: { name: 'search_engineering_docs', arguments: { query: q, top_k: 3 } }
      });
      const hits = JSON.parse(data.result.content[0].text);
      box.innerHTML = hits.map((h, i) => `
        <div class="bg-zinc-900 border ${i===0 ? 'border-amber-500/60' : 'border-zinc-800'} rounded-2xl p-5 space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <span class="px-2 py-0.5 rounded bg-amber-500 text-zinc-950 text-xs font-bold">#${i+1}</span>
              <span class="text-xs font-mono text-amber-400">${h.doc_id} • ${h.equipment_code}</span>
            </div>
            <div class="flex gap-2 text-[11px] font-mono text-zinc-400">
              <span>RRF: <b class="text-zinc-100">${h.rrf_score}</b></span>
              <span>BM25: #${h.bm25_rank}</span>
              <span>Vec: #${h.vector_rank}</span>
            </div>
          </div>
          <h3 class="font-semibold text-base">${h.title}</h3>
          <p class="text-sm text-zinc-300 leading-relaxed">${h.content}</p>
          <div class="text-[11px] text-zinc-500">Source: ${h.source_section}</div>
        </div>`).join('');
    }

    document.getElementById('search-btn').onclick = runSearch;
    document.querySelectorAll('.preset').forEach(b => b.onclick = () => {
      document.getElementById('query-input').value = b.dataset.q;
      runSearch();
    });
    document.getElementById('list-tools-btn').onclick = async () => {
      const data = await callMcp({ jsonrpc: '2.0', id: 1, method: 'tools/list' });
      document.getElementById('results').innerHTML =
        '<pre class="bg-zinc-900 border border-zinc-800 rounded-2xl p-4 text-xs font-mono text-amber-300 overflow-x-auto">' +
        JSON.stringify(data.result.tools, null, 2) + '</pre>';
    };

    checkHealth();
    runSearch();
  </script>
</body>
</html>
"""