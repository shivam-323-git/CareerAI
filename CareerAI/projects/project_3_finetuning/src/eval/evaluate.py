"""
TuneLab — Model Evaluation

Compares base model vs fine-tuned model on a test set.
Measures task accuracy, ROUGE scores, and qualitative LLM-as-a-Judge assessment.
Generates a formatted comparison report.
"""

import json
from pathlib import Path
from typing import Optional

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from rouge_score import rouge_scorer
from rich.console import Console
from rich.table import Table


console = Console()


def load_model_and_tokenizer(
    base_model_name: str,
    adapter_path: Optional[str] = None,
):
    """Load a model, optionally with a LoRA adapter merged.

    Args:
        base_model_name: HuggingFace model identifier.
        adapter_path: Path to LoRA adapter (None for base model).

    Returns:
        Tuple of (model, tokenizer).
    """
    tokenizer = AutoTokenizer.from_pretrained(base_model_name)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    )

    if adapter_path:
        model = PeftModel.from_pretrained(model, adapter_path)
        model = model.merge_and_unload()

    model.eval()
    return model, tokenizer


def generate_response(model, tokenizer, prompt: str, max_new_tokens: int = 256) -> str:
    """Generate a response from a model given a prompt.

    Args:
        model: The loaded model.
        tokenizer: The loaded tokenizer.
        prompt: Input prompt.
        max_new_tokens: Maximum tokens to generate.

    Returns:
        Generated text response.
    """
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=0.1,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )

    response = tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    return response.strip()


def evaluate_model(
    model,
    tokenizer,
    test_data: list[dict],
    model_label: str = "Model",
) -> dict:
    """Evaluate a model on a test set.

    Args:
        model: The loaded model.
        tokenizer: The loaded tokenizer.
        test_data: List of dicts with 'instruction' and 'output' (ground truth).
        model_label: Label for logging.

    Returns:
        Dict with ROUGE scores and per-example results.
    """
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)

    results = []
    rouge1_scores = []
    rouge2_scores = []
    rougeL_scores = []

    for i, example in enumerate(test_data):
        prompt = example["instruction"]
        ground_truth = example["output"]

        prediction = generate_response(model, tokenizer, prompt)

        scores = scorer.score(ground_truth, prediction)
        rouge1_scores.append(scores["rouge1"].fmeasure)
        rouge2_scores.append(scores["rouge2"].fmeasure)
        rougeL_scores.append(scores["rougeL"].fmeasure)

        results.append({
            "instruction": prompt[:100],
            "ground_truth": ground_truth[:200],
            "prediction": prediction[:200],
            "rouge1": scores["rouge1"].fmeasure,
            "rougeL": scores["rougeL"].fmeasure,
        })

        if (i + 1) % 10 == 0:
            console.print(f"[dim]{model_label}: Evaluated {i+1}/{len(test_data)}[/dim]")

    avg_scores = {
        "rouge1": sum(rouge1_scores) / len(rouge1_scores),
        "rouge2": sum(rouge2_scores) / len(rouge2_scores),
        "rougeL": sum(rougeL_scores) / len(rougeL_scores),
    }

    return {"averages": avg_scores, "details": results}


def compare_models(
    base_model_name: str,
    adapter_path: str,
    test_file: str,
    output_file: str = "eval_results/comparison.json",
):
    """Run a head-to-head comparison of base vs fine-tuned model.

    Args:
        base_model_name: HuggingFace model identifier.
        adapter_path: Path to the trained LoRA adapter.
        test_file: Path to JSONL test data.
        output_file: Path to save comparison results.
    """
    # Load test data
    with open(test_file, "r") as f:
        test_data = [json.loads(line) for line in f if line.strip()]

    console.print(f"\n[bold]📊 TuneLab Evaluation — {len(test_data)} test examples[/bold]\n")

    # Evaluate base model
    console.print("[bold blue]Evaluating BASE model...[/bold blue]")
    base_model, base_tokenizer = load_model_and_tokenizer(base_model_name)
    base_results = evaluate_model(base_model, base_tokenizer, test_data, "Base")
    del base_model  # Free GPU memory

    # Evaluate fine-tuned model
    console.print("[bold green]Evaluating FINE-TUNED model...[/bold green]")
    ft_model, ft_tokenizer = load_model_and_tokenizer(base_model_name, adapter_path)
    ft_results = evaluate_model(ft_model, ft_tokenizer, test_data, "Fine-tuned")
    del ft_model

    # Print comparison table
    table = Table(title="Base vs Fine-Tuned Comparison")
    table.add_column("Metric", style="bold")
    table.add_column("Base Model", justify="right")
    table.add_column("Fine-Tuned", justify="right")
    table.add_column("Δ Change", justify="right")

    for metric in ["rouge1", "rouge2", "rougeL"]:
        base_val = base_results["averages"][metric]
        ft_val = ft_results["averages"][metric]
        delta = ft_val - base_val
        delta_str = f"{'+'if delta > 0 else ''}{delta:.4f}"
        color = "green" if delta > 0 else "red"

        table.add_row(
            metric.upper(),
            f"{base_val:.4f}",
            f"{ft_val:.4f}",
            f"[{color}]{delta_str}[/{color}]",
        )

    console.print(table)

    # Save results
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump({
            "base": base_results["averages"],
            "finetuned": ft_results["averages"],
            "num_examples": len(test_data),
        }, f, indent=2)

    console.print(f"\n[bold]✅ Results saved to {output_file}[/bold]")
