
from langchain_huggingface import HuggingFaceEmbeddings
from document_loader import load_documents
from text_splitter import split_documents
from functools import lru_cache


@lru_cache(maxsize=1)
def get_embedding_model():

    #print("DEBUG: Initializing embedding model")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    return embeddings


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    embedding_model = get_embedding_model()

    texts = [chunk.page_content for chunk in chunks]

    vectors = embedding_model.embed_documents(texts)

    print(f"Total chunks: {len(chunks)}")
    print(f"Total vectors: {len(vectors)}")
    print(f"Embedding dimensions: {len(vectors[0])}")

    print("\nFirst 10 values of the first vector:")
    print(vectors[0][:10])
