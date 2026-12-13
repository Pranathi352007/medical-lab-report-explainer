
from sentence_transformers import SentenceTransformer

from backend.rag.document_loader import load_documents
from backend.rag.text_chunker import split_documents


MODEL_NAME = "all-MiniLM-L6-v2"


def generate_embeddings(chunks):

    model = SentenceTransformer(MODEL_NAME)

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    embeddings = model.encode(texts)

    return embeddings


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    embeddings = generate_embeddings(chunks)

    print("\nEMBEDDING GENERATION RESULTS")
    print("=" * 50)

    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(embeddings))
    print("Embedding dimensions:", embeddings.shape[1])

    for index, embedding in enumerate(embeddings):

        print("\nChunk ID:", index)
        print("Embedding vector:")
        print(embedding[:10])
        print("Vector dimensions:", len(embedding))
