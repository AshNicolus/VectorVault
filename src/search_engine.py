import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    print("[WARNING] FAISS not installed → falling back to numpy search")
    FAISS_AVAILABLE = False


def build_faiss_index(embeddings):
    """
    Build an index using FAISS (cosine similarity via inner product).
    """
    ids = list(embeddings.keys())
    
    # Stack embeddings into matrix of shape (num_docs, dim)
    matrix = np.vstack([embeddings[i] for i in ids]).astype("float32")

    # Normalize for cosine similarity
    faiss.normalize_L2(matrix)

    dim = matrix.shape[1]

    # Flat inner product index = cosine similarity when normalized
    index = faiss.IndexFlatIP(dim)
    index.add(matrix)

    print(f"[FAISS] Index built for {len(ids)} documents")
    return index, ids


def search_faiss(index, ids, query_vector, top_k=5):
    """
    Search top_k nearest neighbors using FAISS.
    """
    q = np.array(query_vector).astype("float32")[None, :]
    faiss.normalize_L2(q)

    scores, indices = index.search(q, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        results.append((ids[idx], float(score)))

    return results

def build_numpy_index(embeddings):
    """
    Build a simple cosine similarity index using numpy.
    """
    ids = list(embeddings.keys())
    matrix = np.vstack([embeddings[i] for i in ids])

    # Normalize all doc vectors
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    matrix = matrix / (norms + 1e-9)

    print(f"[NUMPY] Index built for {len(ids)} documents")
    return matrix, ids


def search_numpy(matrix, ids, query_vector, top_k=5):
    """
    Returns top_k similar docs using cosine similarity (numpy).
    """
    q = np.array(query_vector)
    q = q / (np.linalg.norm(q) + 1e-9)

    similarities = matrix @ q   # dot product = cosine similarity

    best = np.argsort(-similarities)[:top_k]

    return [(ids[i], float(similarities[i])) for i in best]
