from chromadb import Client
from chromadb.config import Settings
from chromadb.utils import embedding_functions


def build_chroma_collection(chunks, collection_name="corpus_collection"):
    """
    Builds or retrieves a ChromaDB collection, embedding each chunk
    using a SentenceTransformer. Adds all chunks in the 'chunks' list
    to the collection for fast retrieval.
    """
    # Use a Sentence Transformer model for embeddings
    model_name = 'sentence-transformers/all-MiniLM-L6-v2'
    embed_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_name)

    # Create a ChromaDB client with default settings
    client = Client(Settings())

    # Either get an existing collection or create a new one
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=embed_func
    )

    # Prepare the data: texts, IDs, and metadata
    texts = [chunk["text"] for chunk in chunks]
    ids = [f"chunk_{chunk['doc_id']}_{chunk['chunk_id']}" for chunk in chunks]
    metadatas = [
        {
            'doc_id': chunk['doc_id'],
            'chunk_id': chunk['chunk_id'],
            'category': chunk['category'],
        } for chunk in chunks
    ]

    # Add the documents (chunks) to the collection
    collection.add(documents=texts, ids=ids, metadatas=metadatas)

    return collection
