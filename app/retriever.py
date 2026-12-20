from langchain_chroma import Chroma
from embeddings import get_embedding_model
from vector_store import PERSIST_DIRECTORY, COLLECTION_NAME
from functools import lru_cache

@lru_cache(maxsize=1)
def load_vector_store():
    #print("DEBUG: Initializing Vector store")
    embedding_model = get_embedding_model()

    vector_store = Chroma(
        persist_directory=PERSIST_DIRECTORY,
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model
    )

    return vector_store




def retrieve_documents(question, k=3):
    vector_store = load_vector_store()

    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    return results

if __name__ == "__main__":
    question = input("Enter your question: ")

    results = retrieve_documents(question)

    print(f"Question: {question}")

    for i, document in enumerate(results, start=1):
        print(f"\nResult {i}:")
        print(document.page_content)
        print(f"Source: {document.metadata['source']}")
        print("-" * 50)