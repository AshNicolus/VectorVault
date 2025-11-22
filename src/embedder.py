import json
import numpy as np
from sentence_transformers import SentenceTransformer

from cache_manager import load_cache, get_cached_embedding, set_cached_embedding

MANIFEST_PATH = "../cache/manifest.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def embed_docs():
    """
    Reads manifest.json, loads each doc, and returns embeddings.
    Uses cache to avoid recomputation.
    """
    print("Loading model...")
    model = SentenceTransformer(MODEL_NAME)

    print("Loading cache...")
    cache = load_cache()

    print("Loading manifest...")
    manifest = json.load(open(MANIFEST_PATH))

    embeddings = {}

    for doc in manifest:
        doc_id = doc["doc_id"]
        doc_hash = doc["hash"]

        # TRY CACHE FIRST
        cached = get_cached_embedding(cache, doc_id, doc_hash)
        if cached is not None:
            embeddings[doc_id] = np.array(cached)
            print(f"[CACHE] {doc_id}")
            continue

        # NEED TO RE-EMBED DOCUMENT
        print(f"[EMBEDDING] {doc_id}")

        with open(doc["path"], "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        emb = model.encode(text, show_progress_bar=False).tolist()

        # SAVE TO CACHE
        set_cached_embedding(cache, doc_id, emb, doc_hash)

        embeddings[doc_id] = np.array(emb)

    print("Embedding complete!")
    return embeddings

if __name__ == "__main__":
    embed_docs()