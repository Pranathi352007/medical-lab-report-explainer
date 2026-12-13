from pathlib import Path

import chromadb

from backend.observability.langfuse_tracing import trace_step
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "chroma_db"
COLLECTION_NAME = "cbc_medical_knowledge"
MODEL_NAME = "all-MiniLM-L6-v2"

_model = None
_collection = None


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=str(DB_PATH))
        _collection = client.get_collection(name=COLLECTION_NAME)
    return _collection


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def retrieve_information(query, top_k=2):
    collection = _get_collection()
    count = collection.count()
    if count == 0:
        return []

    with trace_step("labwise_rag_retrieval", metadata={"top_k": top_k, "collection": COLLECTION_NAME}) as span:
        query_embedding = _get_model().encode(query).tolist()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, count)
        )

    retrieved_chunks = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for index, content in enumerate(documents):
        metadata = metadatas[index] or {}
        retrieved_chunks.append({
            "content": content,
            "source": metadata.get("source", "Unknown source"),
            "chunk_id": metadata.get("chunk_id"),
            "distance": distances[index] if index < len(distances) else None
        })

    if span is not None:
        span.update(metadata={
            "top_k": top_k,
            "returned_chunks": len(retrieved_chunks),
            "sources": sorted({chunk["source"] for chunk in retrieved_chunks}),
        })

    return retrieved_chunks
