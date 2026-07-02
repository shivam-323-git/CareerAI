"""
IntelliRAG — Embedding Generator

Generates vector embeddings for document chunks using OpenAI
or other embedding models. Handles batching to stay within
API rate limits.
"""

from typing import List

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from src.config import get_settings


def get_embedding_model() -> OpenAIEmbeddings:
    """Initialize and return the embedding model.

    Returns:
        Configured OpenAIEmbeddings instance.
    """
    settings = get_settings()
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key,
        dimensions=settings.embedding_dimensions,
    )


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of text strings.

    Args:
        texts: List of text strings to embed.

    Returns:
        List of embedding vectors (each a list of floats).
    """
    model = get_embedding_model()
    return model.embed_documents(texts)


def embed_query(query: str) -> List[float]:
    """Generate an embedding for a single query string.

    Args:
        query: The search query to embed.

    Returns:
        Embedding vector as a list of floats.
    """
    model = get_embedding_model()
    return model.embed_query(query)
