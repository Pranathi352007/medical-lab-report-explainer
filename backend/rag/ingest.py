"""Build the local LabWise ChromaDB knowledge base.

Run from the repository root:
    py -m backend.rag.ingest
    py -m backend.rag.ingest --reset

Only files in data/medical_knowledge are ingested. Patient reports and CBC
measurement datasets are deliberately excluded from the educational RAG index.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import chromadb

from backend.rag.document_loader import load_documents
from backend.rag.text_chunker import split_documents
from backend.rag.embedding_generator import generate_embeddings

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "chroma_db"
COLLECTION_NAME = "cbc_medical_knowledge"


def ingest(reset: bool = False) -> dict:
    documents = load_documents()
    if not documents:
        raise RuntimeError(f"No .txt knowledge documents found in {ROOT / 'data' / 'medical_knowledge'}")

    chunks = split_documents(documents)
    if not chunks:
        raise RuntimeError("Document loading succeeded but produced zero text chunks.")

    embeddings = generate_embeddings(chunks)
    if len(embeddings) != len(chunks):
        raise RuntimeError("Embedding count does not match the number of chunks.")

    client = chromadb.PersistentClient(path=str(DB_PATH))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "LabWise educational CBC knowledge base"}
    )
    collection.upsert(
        ids=[f"{chunk['source']}::{chunk['chunk_id']}" for chunk in chunks],
        documents=[chunk["content"] for chunk in chunks],
        embeddings=embeddings.tolist(),
        metadatas=[
            {"source": chunk["source"], "chunk_id": int(chunk["chunk_id"])}
            for chunk in chunks
        ],
    )

    result = {
        "documents_loaded": len(documents),
        "chunks_created": len(chunks),
        "vectors_upserted": len(chunks),
        "collection_count": collection.count(),
        "collection": COLLECTION_NAME,
        "database_path": str(DB_PATH),
        "embedding_model": "all-MiniLM-L6-v2",
    }
    if result["collection_count"] < len(chunks):
        raise RuntimeError("ChromaDB collection count is lower than the number of ingested chunks.")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest LabWise educational knowledge into ChromaDB.")
    parser.add_argument("--reset", action="store_true", help="Delete and rebuild the collection.")
    args = parser.parse_args()
    result = ingest(reset=args.reset)
    print("\nLABWISE KNOWLEDGE-BASE INGESTION")
    for key, value in result.items():
        print(f"{key}: {value}")
    print("\nIngestion completed successfully.")


if __name__ == "__main__":
    main()
