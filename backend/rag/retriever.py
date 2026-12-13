
import chromadb

from sentence_transformers import SentenceTransformer


DB_PATH = "data/chroma_db"
COLLECTION_NAME = "cbc_medical_knowledge"
MODEL_NAME = "all-MiniLM-L6-v2"


def retrieve_information(query, top_k=2):

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    if collection.count() == 0:
        return []

    model = SentenceTransformer(MODEL_NAME)

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    retrieved_chunks = []

    for index in range(len(results["documents"][0])):

        retrieved_chunks.append({
            "content": results["documents"][0][index],
            "source": results["metadatas"][0][index]["source"],
            "chunk_id": results["metadatas"][0][index]["chunk_id"],
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks


if __name__ == "__main__":

    queries = [
        "What is the function of hemoglobin?",
        "What do red blood cells do?",
        "What is the function of white blood cells?",
        "What is the role of platelets?",
        "What does MCV measure?",
        "What is the normal range of hemoglobin for girls of age group greater than or equal to 18?"
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print("QUERY:", query)
        print("=" * 60)

        results = retrieve_information(query, top_k=2)

        if not results:
            print("No relevant information found.")
            continue

        for result in results:

            print("\nSource:", result["source"])
            print("Chunk ID:", result["chunk_id"])
            print("Retrieved Content:")
            print(result["content"])
            print("Similarity Distance:", result["distance"])
            print()
