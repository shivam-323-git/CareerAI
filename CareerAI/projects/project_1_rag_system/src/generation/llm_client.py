"""
IntelliRAG — LLM Client

Unified client for LLM generation. Supports OpenAI (GPT-4o)
and Anthropic (Claude) models. Handles streaming, token counting,
and Langfuse tracing.
"""

from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import get_settings
from src.generation.prompts import SYSTEM_PROMPT, build_rag_prompt


def get_llm() -> ChatOpenAI:
    """Initialize the LLM client.

    Returns:
        Configured ChatOpenAI instance.
    """
    settings = get_settings()
    return ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        openai_api_key=settings.openai_api_key,
    )


def generate_response(
    question: str,
    documents: list,
    system_prompt: Optional[str] = None,
) -> str:
    """Generate a RAG response using the LLM.

    Args:
        question: The user's question.
        documents: Retrieved context documents.
        system_prompt: Optional override for the system prompt.

    Returns:
        Generated response string with citations.
    """
    llm = get_llm()
    rag_prompt = build_rag_prompt(question, documents)

    messages = [
        SystemMessage(content=system_prompt or SYSTEM_PROMPT),
        HumanMessage(content=rag_prompt),
    ]

    response = llm.invoke(messages)
    return response.content
