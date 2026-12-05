import hashlib
import re
import numpy as np
from rank_bm25 import BM25Okapi
from docs_store import INDUSTRIAL_DOCS, EngineeringDoc


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9\-]+", text.lower())

def _local_embed(text: str, dim: int = 128) -> np.ndarray:
    """
    Lightweight deterministic character-trigram + token hashing embedding (zero API key needed).
    In production (Azure OpenAI / Foundry), swap this 1 function with `text-embedding-3-small`.
    """
    vec = np.zeros(dim, dtype=np.float32)
    tokens = _tokenize(text)
    grams = tokens + [text.lower()[i : i + 3] for i in range(max(0, len(text)-2))]
    for g in grams:
        h = int(hashlib.md5(g.encode("utf-8")).hexdigest(),16)
        vec[h % dim] += 1.0 if (h & 1) == 0 else -1.0
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec

class HybridRAGEngine:
    def __init__(self,docs: list[EngineeringDoc] = INDUSTRIAL_DOCS):
        self.docs = docs
        corpus_text = [f"{d.equipment_code} {d.title} {d.content}" for d in docs]
        self._bm25 = BM25Okapi([_tokenize(t) for t in corpus_text])
        self._embeddings = np.vstack([_local_embed(t) for t in corpus_text])
    
    def search(self, query: str, top_k: int = 3, rrf_k: int = 60) -> list[dict]:
        # 1. Sparse BM25 ranking (excels on exact IDs like E-402B, API-618)
        bm25_scores = self._bm25.get_scores(_tokenize(query))
        bm25_order = np.argsort(-bm25_scores)
        bm25_rank = {int(idx): rank + 1 for rank, idx in enumerate(bm25_order)}

        # 2. Dense Cosine Similarity ranking (excels on semantic meaning)
        q_vec = _local_embed(query)
        cos_scores = self._embeddings @ q_vec
        vec_order = np.argsort(-cos_scores)
        vec_rank = {int(idx): rank + 1 for rank, idx in enumerate(vec_order)}

        # 3. Reciprocal Rank Fusion: 1/(k + rank_bm25) + 1/(k + rank_vec)
        fused = []
        for idx, doc in enumerate(self.docs):
            rrf_score = (1.0 / (rrf_k + bm25_rank[idx])) + (1.0 / (rrf_k + vec_rank[idx]))
            fused.append({
                "doc_id": doc.doc_id,
                "equipment_code": doc.equipment_code,
                "title": doc.title,
                "content": doc.content,
                "source_section": doc.source_section,
                "rrf_score": round(rrf_score, 5),
                "bm25_rank": bm25_rank[idx],
                "vector_rank": vec_rank[idx],
            })

        fused.sort(key=lambda x: x["rrf_score"], reverse=True)
        return fused[:top_k]

    def get_by_equipment(self, equipment_code: str) -> list[dict]:
        code = equipment_code.strip().upper()
        return [
            {
                "doc_id": d.doc_id,
                "equipment_code": d.equipment_code,
                "title": d.title,
                "content": d.content,
                "source_section": d.source_section,
            }
            for d in self.docs
            if d.equipment_code.upper() == code
        ]