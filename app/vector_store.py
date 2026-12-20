from langchain_chroma import Chroma
from document_loader import load_documents
from text_splitter import split_documents
from embeddings import get_embedding_model

#defining storage loc

PERSIST_DIRECTORY = "vector_store"
COLLECTION_NAME = "company_policies"


def create_vector_store():
    documents = load_documents()
    chunks = split_documents(documents)
    embedding_model = get_embedding_model()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=PERSIST_DIRECTORY,
        collection_name=COLLECTION_NAME,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )

    return vector_store

if __name__ == "__main__":
    vector_store = create_vector_store()

    print("Vector database created successfully!")
    print(f"Total stored chunks: {len(vector_store.get()['ids'])}")
    print(f"Storage location: {PERSIST_DIRECTORY}")