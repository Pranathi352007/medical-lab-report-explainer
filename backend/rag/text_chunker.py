
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.rag.document_loader import load_documents


def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for document in documents:

        document_chunks = text_splitter.split_text(
            document["content"]
        )

        for index, chunk in enumerate(document_chunks):

            chunks.append({
                "content": chunk,
                "source": document["source"],
                "chunk_id": index
            })

    return chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    print("\nTEXT CHUNKING RESULTS")
    print("=" * 50)

    print("Total documents:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks:

        print("\nChunk ID:", chunk["chunk_id"])
        print("Source:", chunk["source"])
        print("Content:")
        print(chunk["content"])
        print("-" * 50)
