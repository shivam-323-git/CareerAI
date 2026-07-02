"""
IntelliRAG — Vector Store (pgvector)

Manages the pgvector-backed vector store for semantic search.
Handles document insertion, similarity search, and metadata filtering.
"""

from typing import List, Optional

from langchain_core.documents import Document
from langchain_community.vectorstores import PGVector

from src.config import get_settings
from src.ingestion.embedder import get_embedding_model


_vector_store: Optional[PGVector] = None


def get_vector_store(collection_name: str = "intellirag_docs") -> PGVector:
    """Get or create the PGVector store instance.

    Args:
        collection_name: Name of the document collection.

    Returns:
        Configured PGVector instance.
    """
    global _vector_store
    if _vector_store is None:
        settings = get_settings()
        _vector_store = PGVector(
            connection_string=settings.database_url,
            collection_name=collection_name,
            embedding_function=get_embedding_model(),
        )
    return _vector_store


def add_documents(documents: List[Document], collection_name: str = "intellirag_docs") -> List[str]:
    """Add documents to the vector store.

    Args:
        documents: List of Document objects with embeddings.
        collection_name: Target collection name.

    Returns:
        List of document IDs assigned by the store.
    """
    store = get_vector_store(collection_name)
    ids = store.add_documents(documents)
    return ids


def semantic_search(
    query: str,
    top_k: int | None = None,
    collection_name: str = "intellirag_docs",
) -> List[Document]:
    """Perform semantic similarity search.

    Args:
        query: The search query string.
        top_k: Number of results to return (default from settings).
        collection_name: Collection to search.

    Returns:
        List of matching Document objects, ranked by similarity.
    """
    settings = get_settings()
    top_k = top_k or settings.retrieval_top_k
    store = get_vector_store(collection_name)
    return store.similarity_search(query, k=top_k)
