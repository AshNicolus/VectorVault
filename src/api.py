from fastapi import FastAPI
from pydantic import BaseModel
import json
import numpy as np
from sentence_transformers import SentenceTransformer

from embedder import embed_docs
from search_engine import (
    FAISS_AVAILABLE,
    build_faiss_index,
    search_faiss,
    build_numpy_index,
    search_numpy
)


app = FastAPI()

MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
print("Loading embeddings...")
embeddings = embed_docs()

print("Building Vector Index...")

if FAISS_AVAILABLE:
    index,ids = build_faiss_index(embeddings)
    USE_FAISS = True
else:
    matrix,ids = build_numpy_index(embeddings)
    USE_FAISS = False

print("Loading manifest...")
manifest = json.load(open("../cache/manifest.json"))
manifest_map = {m["doc_id"]: m for m in manifest}

class SearchQuery(BaseModel):
    query: str
    top_k: int = 5 
def explain_match(query, preview):
    q_tokens = set(query.lower().split())
    d_tokens = set(preview.lower().split())

    overlap = q_tokens & d_tokens
    overlap_ratio = len(overlap) / (len(q_tokens) + 1e-9)

    return {
        "overlap_keywords": list(overlap),
        "overlap_ratio": overlap_ratio
    }

@app.post("/search")
def search_api(payload: SearchQuery):

    q_emb = MODEL.encode(payload.query)

    if USE_FAISS:
        results = search_faiss(index, ids, q_emb, payload.top_k)
    else:
        results = search_numpy(matrix, ids, q_emb, payload.top_k)
    output = []
    for doc_id, score in results:
        meta = manifest_map.get(doc_id, {})
        preview = meta.get("preview", "")

        explanation = explain_match(payload.query, preview)

        output.append({
            "doc_id": doc_id,
            "score": score,
            "preview": preview[:300],
            "explanation": explanation
        })

    return {"results": output}



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)