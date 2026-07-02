"""
IntelliRAG — BM25 Sparse Retrieval

Implements keyword-based BM25 retrieval as the sparse component
of the hybrid search strategy. BM25 catches exact keyword matches
that semantic search often misses (e.g., product codes, acronyms).
"""

from typing import List, Optional

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi


class BM25Store:
    """In-memory BM25 index for sparse retrieval.

    Maintains a parallel index alongside the vector store.
    Documents are tokenized and indexed on insertion.
    """

    def __init__(self):
        self._documents: List[Document] = []
        self._tokenized_corpus: List[List[str]] = []
        self._bm25: Optional[BM25Okapi] = None

    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to the BM25 index.

        Args:
            documents: List of Document objects to index.
        """
        self._documents.extend(documents)
        self._tokenized_corpus.extend(
            [self._tokenize(doc.page_content) for doc in documents]
        )
        # Rebuild index (BM25Okapi requires full corpus at init)
        self._bm25 = BM25Okapi(self._tokenized_corpus)

    def search(self, query: str, top_k: int = 25) -> List[Document]:
        """Search the BM25 index.

        Args:
            query: The search query string.
            top_k: Number of top results to return.

        Returns:
            List of matching Document objects ranked by BM25 score.
        """
        if self._bm25 is None or not self._documents:
            return []

        tokenized_query = self._tokenize(query)
        scores = self._bm25.get_scores(tokenized_query)

        # Get top-k indices sorted by score descending
        top_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )[:top_k]

        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                doc = self._documents[idx].copy()
                doc.metadata["bm25_score"] = float(scores[idx])
                results.append(doc)

        return results

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple whitespace tokenization with lowercasing.

        Args:
            text: Text to tokenize.

        Returns:
            List of lowercase tokens.
        """
        return text.lower().split()
