import json
import os
import time

CACHE_PATH = "../cache/embeddings.json"

def load_cache():
    """
    Loads the cache file if exists.
    Returns a dict: {doc_id -> {embedding, hash, updated_at}}
    """
    if not os.path.exists(CACHE_PATH):
        return {}

    with open(CACHE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_cache(cache):
    """
    Writes updated cache back to disk.
    """
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)

    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f)


def get_cached_embedding(cache, doc_id, doc_hash):
    """
    If cached embedding exists AND hash matches, reuse it.
    """
    entry = cache.get(doc_id)

    if entry and entry.get("hash") == doc_hash:
        return entry.get("embedding")

    return None


def set_cached_embedding(cache, doc_id, embedding, doc_hash):
    """
    Stores embedding to cache.
    """
    cache[doc_id] = {
        "doc_id": doc_id,
        "embedding": embedding,
        "hash": doc_hash,
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")
    }

    save_cache(cache)
