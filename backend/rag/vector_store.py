
import chromadb

from backend.rag.document_loader import load_documents
from backend.rag.text_chunker import split_documents
from backend.rag.embedding_generator import generate_embeddings


DB_PATH = "data/chroma_db"
COLLECTION_NAME = "cbc_medical_knowledge"


def store_embeddings():

    documents = load_documents()
    chunks = split_documents(documents)

    embeddings = generate_embeddings(chunks)

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    collection.upsert(
        ids=[
            f"{chunk['source']}_{chunk['chunk_id']}"
            for chunk in chunks
        ],
        documents=[
            chunk["content"]
            for chunk in chunks
        ],
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"]
            }
            for chunk in chunks
        ]
    )

    print("\nVECTOR DATABASE RESULTS")
    print("=" * 50)

    print("Total chunks stored:", collection.count())
    print("Collection name:", COLLECTION_NAME)


if __name__ == "__main__":

    store_embeddings()
