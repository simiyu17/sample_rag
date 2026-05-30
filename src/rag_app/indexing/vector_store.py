import chromadb
from chromadb.utils import embedding_functions

def get_chroma_collection(collection_name: str, api_key: str):
    """Initializes local persistent storage and hooks up OpenAI Embeddings."""
    # Saves data to a physical data/ directory in your workspace
    chroma_client = chromadb.PersistentClient(path="./data/chroma_db")
    
    openai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=api_key,
        model_name="text-embedding-3-small"
    )
    
    return chroma_client.get_or_create_collection(
        name=collection_name, 
        embedding_function=openai_ef
    )

def add_to_vector_store(collection, chunks: list[str], source_filename: str):
    """Generates unique IDs and indexes data chunks into ChromaDB."""
    if not chunks:
        return
        
    ids = [f"{source_filename}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": source_filename} for _ in range(len(chunks))]
    
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )