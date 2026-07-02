"""
IntelliRAG — Smart Chunking Engine

Implements multiple chunking strategies:
1. Recursive Character Splitting (default, robust)
2. Parent-Child Chunking (hierarchical, for better context)

The chunker preserves metadata through the splitting process
and adds chunk-level metadata (chunk_id, chunk_index) for
citation and evaluation purposes.
"""

import uuid
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import get_settings


def recursive_chunk(
    documents: List[Document],
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> List[Document]:
    """Split documents using recursive character text splitting.

    This is the default strategy — robust across document types.
    Splits on paragraph breaks, then sentences, then words.

    Args:
        documents: List of Document objects to chunk.
        chunk_size: Max characters per chunk (default from settings).
        chunk_overlap: Overlap between chunks (default from settings).

    Returns:
        List of chunked Document objects with added metadata.
    """
    settings = get_settings()
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)

    # Enrich each chunk with tracking metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = str(uuid.uuid4())
        chunk.metadata["chunk_index"] = i
        chunk.metadata["chunk_size"] = len(chunk.page_content)

    return chunks


def parent_child_chunk(
    documents: List[Document],
    parent_chunk_size: int | None = None,
    child_chunk_size: int | None = None,
) -> tuple[List[Document], List[Document]]:
    """Split documents into parent (context) and child (retrieval) chunks.

    Strategy: Large parent chunks preserve context. Small child chunks
    are embedded and retrieved. When a child matches, its parent chunk
    is sent to the LLM for richer context.

    Args:
        documents: List of Document objects.
        parent_chunk_size: Size of parent chunks (default from settings).
        child_chunk_size: Size of child chunks (default from settings).

    Returns:
        Tuple of (parent_chunks, child_chunks). Each child has a
        'parent_chunk_id' in metadata linking to its parent.
    """
    settings = get_settings()
    parent_chunk_size = parent_chunk_size or settings.chunk_size
    child_chunk_size = child_chunk_size or settings.child_chunk_size

    # First pass: create parent chunks
    parent_splitter = RecursiveCharacterTextSplitter(
        chunk_size=parent_chunk_size,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    parent_chunks = parent_splitter.split_documents(documents)

    for i, parent in enumerate(parent_chunks):
        parent.metadata["chunk_id"] = str(uuid.uuid4())
        parent.metadata["chunk_index"] = i
        parent.metadata["chunk_type"] = "parent"

    # Second pass: split each parent into child chunks
    child_splitter = RecursiveCharacterTextSplitter(
        chunk_size=child_chunk_size,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_child_chunks: List[Document] = []
    for parent in parent_chunks:
        parent_doc = Document(
            page_content=parent.page_content,
            metadata=parent.metadata.copy(),
        )
        children = child_splitter.split_documents([parent_doc])
        for j, child in enumerate(children):
            child.metadata["chunk_id"] = str(uuid.uuid4())
            child.metadata["parent_chunk_id"] = parent.metadata["chunk_id"]
            child.metadata["child_index"] = j
            child.metadata["chunk_type"] = "child"
        all_child_chunks.extend(children)

    return parent_chunks, all_child_chunks
