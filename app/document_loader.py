from pathlib import Path
from langchain_core.documents import Document

DATA_DIR = Path("data")


def load_documents():
    documents = []

    for file_path in DATA_DIR.rglob("*.txt"):
        text = file_path.read_text(encoding="utf-8")

        document = Document(
            page_content=text,
            metadata={
                "source": file_path.as_posix(),
                "department": file_path.parent.name
            }
        )

        documents.append(document)

    return documents


if __name__ == "__main__": #This condition ensures that our testing code executes when we run this file directly, but not when we import its function into another Python file.
    documents = load_documents()

    print(f"Total documents loaded: {len(documents)}")

    print("\nFirst document:")
    print(documents[0].page_content)

    print("\nMetadata:")
    print(documents[0].metadata)