import sys
import chromadb
from sentence_transformers import SentenceTransformer

from config import DB_DIR, COLLECTION_NAME, EMBED_MODEL

_model = None
_collection = None


def _load():
    """Load the embedding model and database once, then reuse them."""
    global _model, _collection
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL, device="cpu")
    if _collection is None:
        client = chromadb.PersistentClient(path=str(DB_DIR))
        _collection = client.get_collection(COLLECTION_NAME)
    return _model, _collection


def retrieve(question, k=5):
    """Return the k most relevant chunks, best first."""
    model, collection = _load()
    query_vec = model.encode([question], normalize_embeddings=True).tolist()
    result = collection.query(
        query_embeddings=query_vec,
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for doc, meta, dist in zip(
        result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        hits.append({
            "text": doc,
            "source": meta["source"],
            "page": meta["page"],
            "distance": dist,
            "similarity": 1 - dist,  # cosine distance -> cosine similarity
        })
    return hits


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is gender socialization?"
    print(f"Question: {question}")
    for rank, hit in enumerate(retrieve(question), start=1):
        print(f"\n#{rank}  similarity={hit['similarity']:.3f}  [{hit['source']}, page {hit['page']}]")
        print(hit["text"][:300] + "...")
