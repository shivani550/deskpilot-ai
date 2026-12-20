from langchain_text_splitters import RecursiveCharacterTextSplitter
from document_loader import load_documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    return chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    print(f"Total documents: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    print("\nFirst chunk:")
    print(chunks[0].page_content)

    print("\nChunk metadata:")
    print(chunks[0].metadata)