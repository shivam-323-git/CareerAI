"""
IntelliRAG — RAGAS Evaluation Pipeline

Automated evaluation of the RAG pipeline using the RAGAS framework.
Measures:
- Faithfulness: Are generated claims supported by context?
- Answer Relevance: Does the answer address the question?
- Context Precision: Are relevant chunks ranked higher?
- Context Recall: Were all necessary chunks retrieved?

Supports running evaluations against curated test sets and
tracking metrics over time for regression detection.
"""

from dataclasses import dataclass, field
from typing import Optional
import json
from pathlib import Path
from datetime import datetime

from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)
from datasets import Dataset

from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank
from src.generation.llm_client import generate_response
from src.generation.prompts import format_context
from src.config import get_settings


@dataclass
class EvalResult:
    """Single evaluation run result."""
    timestamp: str
    num_questions: int
    faithfulness: float
    answer_relevancy: float
    context_precision: float
    context_recall: float
    avg_latency_ms: float = 0.0
    details: list = field(default_factory=list)


def load_test_set(test_set_path: str | Path) -> list[dict]:
    """Load a curated Q&A test set from a JSON file.

    Expected format:
    [
        {
            "question": "What is...",
            "ground_truth": "The answer is...",
            "contexts": ["optional pre-defined contexts"]
        },
        ...
    ]

    Args:
        test_set_path: Path to the JSON test set file.

    Returns:
        List of test case dictionaries.
    """
    with open(test_set_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_evaluation(
    test_set_path: str | Path,
    results_dir: str | Path = "eval_results",
) -> EvalResult:
    """Run a full RAGAS evaluation against a test set.

    For each question in the test set:
    1. Runs the full RAG pipeline (retrieve → rerank → generate)
    2. Collects the answer, contexts, and ground truth
    3. Evaluates using RAGAS metrics

    Args:
        test_set_path: Path to the JSON test set.
        results_dir: Directory to save evaluation results.

    Returns:
        EvalResult with aggregate metrics.
    """
    import time

    settings = get_settings()
    test_cases = load_test_set(test_set_path)

    questions = []
    answers = []
    contexts = []
    ground_truths = []
    latencies = []

    for case in test_cases:
        question = case["question"]
        ground_truth = case.get("ground_truth", "")

        # Run the RAG pipeline
        start = time.time()

        # Retrieve
        candidates = hybrid_search(question, top_k=settings.retrieval_top_k)

        # Rerank
        top_docs = rerank(question, candidates, top_n=settings.final_top_k)

        # Generate
        answer = generate_response(question, top_docs)

        elapsed_ms = (time.time() - start) * 1000

        # Collect results
        questions.append(question)
        answers.append(answer)
        contexts.append([doc.page_content for doc in top_docs])
        ground_truths.append(ground_truth)
        latencies.append(elapsed_ms)

    # Build RAGAS dataset
    eval_dataset = Dataset.from_dict({
        "question": questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths,
    })

    # Run RAGAS evaluation
    result = evaluate(
        dataset=eval_dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
    )

    # Build result object
    eval_result = EvalResult(
        timestamp=datetime.now().isoformat(),
        num_questions=len(test_cases),
        faithfulness=float(result["faithfulness"]),
        answer_relevancy=float(result["answer_relevancy"]),
        context_precision=float(result["context_precision"]),
        context_recall=float(result["context_recall"]),
        avg_latency_ms=sum(latencies) / len(latencies) if latencies else 0,
    )

    # Save results to disk
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    result_file = results_dir / f"eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    with open(result_file, "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": eval_result.timestamp,
            "num_questions": eval_result.num_questions,
            "faithfulness": eval_result.faithfulness,
            "answer_relevancy": eval_result.answer_relevancy,
            "context_precision": eval_result.context_precision,
            "context_recall": eval_result.context_recall,
            "avg_latency_ms": eval_result.avg_latency_ms,
        }, f, indent=2)

    return eval_result


def print_eval_report(result: EvalResult) -> str:
    """Format an evaluation result as a readable report.

    Args:
        result: The EvalResult to format.

    Returns:
        Formatted report string.
    """
    report = f"""
╔══════════════════════════════════════════╗
║        IntelliRAG Evaluation Report      ║
╠══════════════════════════════════════════╣
║  Timestamp:        {result.timestamp[:19]}      ║
║  Questions Tested: {result.num_questions:<22}║
╠══════════════════════════════════════════╣
║  Faithfulness:     {result.faithfulness:.4f}                ║
║  Answer Relevancy: {result.answer_relevancy:.4f}                ║
║  Context Precision:{result.context_precision:.4f}                ║
║  Context Recall:   {result.context_recall:.4f}                ║
║  Avg Latency:      {result.avg_latency_ms:.0f}ms                  ║
╠══════════════════════════════════════════╣
║  Targets:                                ║
║    Faithfulness     > 0.95  {"✅ PASS" if result.faithfulness > 0.95 else "❌ FAIL"}       ║
║    Context Recall   > 0.85  {"✅ PASS" if result.context_recall > 0.85 else "❌ FAIL"}       ║
║    Avg Latency      < 1500ms {"✅ PASS" if result.avg_latency_ms < 1500 else "❌ FAIL"}      ║
╚══════════════════════════════════════════╝
"""
    return report
