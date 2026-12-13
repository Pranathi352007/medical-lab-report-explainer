
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

KNOWLEDGE_FOLDER = PROJECT_ROOT / "data" / "medical_knowledge"


def load_documents():

    documents = []

    for file_path in KNOWLEDGE_FOLDER.glob("*.txt"):

        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

        if content.strip():

            document = {
                "content": content,
                "source": file_path.name
            }

            documents.append(document)

    return documents


if __name__ == "__main__":

    documents = load_documents()

    print("DOCUMENT LOADING RESULTS")
    print("=" * 50)

    print("Total documents loaded:", len(documents))

    for document in documents:

        print("\nSource:", document["source"])
        print("Content length:", len(document["content"]), "characters")
        print("Preview:")
        print(document["content"][:200])
        print("-" * 50)
