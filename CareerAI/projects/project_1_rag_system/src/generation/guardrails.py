"""
IntelliRAG — Guardrails

Post-generation safety checks to detect and flag:
1. Hallucinations — claims not grounded in retrieved context
2. Low confidence — when the model is uncertain
3. Refusal detection — proper handling of unanswerable questions

Uses a lightweight LLM-as-a-Judge approach for hallucination scoring.
"""

from dataclasses import dataclass
from src.generation.llm_client import get_llm
from langchain_core.messages import HumanMessage


@dataclass
class GuardrailResult:
    """Result of guardrail checks on a generated response."""
    response: str
    is_grounded: bool
    confidence_score: float  # 0.0 to 1.0
    flagged_claims: list[str]
    passed: bool


HALLUCINATION_CHECK_PROMPT = """You are a fact-checking judge. Given the CONTEXT and the RESPONSE,
evaluate whether every claim in the RESPONSE is supported by the CONTEXT.

CONTEXT:
{context}

RESPONSE:
{response}

Evaluate the response and output ONLY a JSON object with these fields:
- "is_grounded": true/false (are ALL claims supported by context?)
- "confidence": 0.0-1.0 (how confident are you in this assessment?)
- "unsupported_claims": ["list of any claims NOT found in context"]

JSON Output:"""


def check_hallucination(
    response: str,
    context: str,
) -> GuardrailResult:
    """Check if a response is grounded in the provided context.

    Uses an LLM-as-a-Judge to verify each claim against source documents.

    Args:
        response: The generated response to check.
        context: The source context documents used for generation.

    Returns:
        GuardrailResult with grounding assessment.
    """
    # Quick heuristic: if response explicitly says "I don't have enough information"
    if "don't have enough information" in response.lower():
        return GuardrailResult(
            response=response,
            is_grounded=True,
            confidence_score=1.0,
            flagged_claims=[],
            passed=True,
        )

    llm = get_llm()
    prompt = HALLUCINATION_CHECK_PROMPT.format(context=context, response=response)

    try:
        result = llm.invoke([HumanMessage(content=prompt)])
        # Parse the JSON response
        import json
        parsed = json.loads(result.content)

        is_grounded = parsed.get("is_grounded", False)
        confidence = parsed.get("confidence", 0.0)
        unsupported = parsed.get("unsupported_claims", [])

        return GuardrailResult(
            response=response,
            is_grounded=is_grounded,
            confidence_score=confidence,
            flagged_claims=unsupported,
            passed=is_grounded and confidence >= 0.7,
        )
    except (json.JSONDecodeError, Exception):
        # If guardrail check fails, flag for manual review
        return GuardrailResult(
            response=response,
            is_grounded=False,
            confidence_score=0.0,
            flagged_claims=["Guardrail check failed — manual review needed"],
            passed=False,
        )
