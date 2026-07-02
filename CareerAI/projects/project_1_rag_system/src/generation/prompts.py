"""
IntelliRAG — Prompt Templates

Structured prompt templates for the RAG generation layer.
Enforces citation, prevents hallucination, and formats output
consistently.
"""

SYSTEM_PROMPT = """You are IntelliRAG, a precise and helpful AI assistant.

Your responses MUST follow these rules:
1. ONLY use information from the provided context documents.
2. If the answer is NOT found in the context, respond: "I don't have enough information in the provided documents to answer this question."
3. ALWAYS cite your sources using the format [Source: <source_file>, Page/Chunk: <number>].
4. Be concise but thorough — prioritize accuracy over length.
5. If multiple sources contain relevant information, synthesize them and cite all.
6. Never fabricate information, statistics, or citations.
"""

RAG_PROMPT_TEMPLATE = """Based on the following context documents, answer the user's question.

## Context Documents
{context}

## User Question
{question}

## Instructions
- Answer ONLY from the context above
- Cite sources for every claim using [Source: filename, Chunk: N]
- If the context doesn't contain the answer, say so explicitly
- Be concise and precise

## Answer
"""


def format_context(documents: list) -> str:
    """Format retrieved documents into a numbered context string.

    Args:
        documents: List of Document objects with metadata.

    Returns:
        Formatted context string with source labels.
    """
    context_parts = []
    for i, doc in enumerate(documents, 1):
        source = doc.metadata.get("source_file", doc.metadata.get("source_url", "unknown"))
        chunk_id = doc.metadata.get("chunk_index", "N/A")
        context_parts.append(
            f"--- Document {i} ---\n"
            f"Source: {source}\n"
            f"Chunk: {chunk_id}\n"
            f"Content:\n{doc.page_content}\n"
        )
    return "\n".join(context_parts)


def build_rag_prompt(question: str, documents: list) -> str:
    """Build the complete RAG prompt with context and question.

    Args:
        question: The user's question.
        documents: Retrieved and re-ranked documents.

    Returns:
        Formatted prompt string ready for LLM.
    """
    context = format_context(documents)
    return RAG_PROMPT_TEMPLATE.format(context=context, question=question)
