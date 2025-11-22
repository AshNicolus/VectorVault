from embedder import embed_docs
from search_engine import *

embs = embed_docs()

if FAISS_AVAILABLE:
    index, ids = build_faiss_index(embs)
    print("Using FAISS")
    # Query with the first document (should return itself with score ~1.0)
    query_vec = embs[ids[0]]
    print(search_faiss(index, ids, query_vec, 3))

else:
    print("Using NumPy")
    matrix, ids = build_numpy_index(embs)
    query_vec = embs[ids[0]]
    print(search_numpy(matrix, ids, query_vec, 3))
