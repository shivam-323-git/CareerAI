"""
IntelliRAG — Hybrid Search Orchestrator

Combines BM25 (sparse) and semantic (dense) retrieval results
using Reciprocal Rank Fusion (RRF). This hybrid approach captures
both exact keyword matches AND semantic meaning.

RRF Formula: score(d) = Σ 1 / (k + rank_i(d))
where k=60 is a constant and rank_i(d) is the rank of document d
in the i-th result list.
"""

from typing import List

from langchain_core.documents import Document

from src.retrieval.vector_store import semantic_search
from src.retrieval.bm25_store import BM25Store
from src.config import get_settings


# Module-level BM25 store instance
_bm25_store = BM25Store()


def get_bm25_store() -> BM25Store:
    """Get the global BM25 store instance."""
    return _bm25_store


def reciprocal_rank_fusion(
    result_lists: List[List[Document]],
    k: int = 60,
) -> List[Document]:
    """Fuse multiple ranked result lists using Reciprocal Rank Fusion.

    Args:
        result_lists: List of ranked Document lists from different retrievers.
        k: RRF constant (default 60, per the original paper).

    Returns:
        Single fused list of Documents ranked by combined RRF score.
    """
    # Track scores by document content hash (since same doc may appear in multiple lists)
    doc_scores: dict[str, float] = {}
    doc_map: dict[str, Document] = {}

    for result_list in result_lists:
        for rank, doc in enumerate(result_list):
            # Use content hash as dedup key
            doc_key = hash(doc.page_content)
            rrf_score = 1.0 / (k + rank + 1)

            if doc_key in doc_scores:
                doc_scores[doc_key] += rrf_score
            else:
                doc_scores[doc_key] = rrf_score
                doc_map[doc_key] = doc

    # Sort by fused score descending
    sorted_keys = sorted(doc_scores, key=doc_scores.get, reverse=True)

    fused_results = []
    for key in sorted_keys:
        doc = doc_map[key].copy()
        doc.metadata["rrf_score"] = doc_scores[key]
        fused_results.append(doc)

    return fused_results


def hybrid_search(query: str, top_k: int | None = None) -> List[Document]:
    """Perform hybrid search combining BM25 and semantic retrieval.

    Uses Reciprocal Rank Fusion to merge results from both retrievers.

    Args:
        query: The search query.
        top_k: Number of results to return after fusion.

    Returns:
        Fused list of Document objects.
    """
    settings = get_settings()
    top_k = top_k or settings.retrieval_top_k

    # Run both retrievers
    semantic_results = semantic_search(query, top_k=top_k)
    bm25_results = _bm25_store.search(query, top_k=top_k)

    # Fuse results
    fused = reciprocal_rank_fusion([semantic_results, bm25_results])

    return fused[:top_k]
