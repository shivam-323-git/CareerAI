"""
IntelliRAG — Cross-Encoder Re-Ranker

After hybrid search returns top-K candidates, the re-ranker
uses a cross-encoder model to score each (query, document) pair
with much higher accuracy than bi-encoder similarity.

This dramatically improves precision — the right chunks float
to the top.
"""

from typing import List

import cohere
from langchain_core.documents import Document

from src.config import get_settings


def rerank(
    query: str,
    documents: List[Document],
    top_n: int | None = None,
) -> List[Document]:
    """Re-rank documents using Cohere's cross-encoder re-ranker.

    Args:
        query: The original search query.
        documents: Candidate documents from hybrid search.
        top_n: Number of top results to return after re-ranking.

    Returns:
        Re-ranked list of Document objects (top_n most relevant).
    """
    settings = get_settings()
    top_n = top_n or settings.rerank_top_n

    if not documents:
        return []

    if not settings.cohere_api_key:
        # Fallback: return documents as-is if no Cohere key configured
        return documents[:top_n]

    client = cohere.Client(api_key=settings.cohere_api_key)

    # Extract text content for re-ranking
    texts = [doc.page_content for doc in documents]

    response = client.rerank(
        model=settings.rerank_model,
        query=query,
        documents=texts,
        top_n=top_n,
    )

    # Map re-ranked results back to Document objects
    reranked_documents = []
    for result in response.results:
        doc = documents[result.index].copy()
        doc.metadata["rerank_score"] = result.relevance_score
        reranked_documents.append(doc)

    return reranked_documents
