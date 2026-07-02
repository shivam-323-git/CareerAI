"""
TuneLab — Data Formatting & Preparation

Converts raw instruction data into the format required for SFT training.
Supports Alpaca and ChatML prompt templates.
Handles cleaning, deduplication, tokenization length filtering, and splitting.
"""

import json
from pathlib import Path
from typing import Optional

from datasets import Dataset, DatasetDict


# --- Prompt Templates ---

ALPACA_TEMPLATE = """Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{input}

### Response:
{output}"""

ALPACA_NO_INPUT_TEMPLATE = """Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response:
{output}"""

CHATML_TEMPLATE = """<|im_start|>system
You are a helpful assistant.<|im_end|>
<|im_start|>user
{instruction}{input_suffix}<|im_end|>
<|im_start|>assistant
{output}<|im_end|>"""


def format_alpaca(example: dict) -> dict:
    """Format a single example using the Alpaca template.

    Args:
        example: Dict with 'instruction', optional 'input', and 'output'.

    Returns:
        Dict with 'text' field containing the formatted prompt.
    """
    if example.get("input", "").strip():
        text = ALPACA_TEMPLATE.format(
            instruction=example["instruction"],
            input=example["input"],
            output=example["output"],
        )
    else:
        text = ALPACA_NO_INPUT_TEMPLATE.format(
            instruction=example["instruction"],
            output=example["output"],
        )
    return {"text": text}


def format_chatml(example: dict) -> dict:
    """Format a single example using the ChatML template.

    Args:
        example: Dict with 'instruction', optional 'input', and 'output'.

    Returns:
        Dict with 'text' field containing the formatted prompt.
    """
    input_text = example.get("input", "").strip()
    input_suffix = f"\n{input_text}" if input_text else ""

    text = CHATML_TEMPLATE.format(
        instruction=example["instruction"],
        input_suffix=input_suffix,
        output=example["output"],
    )
    return {"text": text}


def load_and_format_dataset(
    data_path: str | Path,
    template: str = "alpaca",
    max_samples: Optional[int] = None,
    test_size: float = 0.1,
    val_size: float = 0.1,
    seed: int = 42,
) -> DatasetDict:
    """Load raw data and format it for training.

    Args:
        data_path: Path to JSONL file with instruction data.
        template: "alpaca" or "chatml".
        max_samples: Maximum number of samples to use (None = all).
        test_size: Fraction for test split.
        val_size: Fraction for validation split.
        seed: Random seed for reproducibility.

    Returns:
        DatasetDict with 'train', 'validation', 'test' splits.
    """
    # Load raw data
    with open(data_path, "r", encoding="utf-8") as f:
        raw_data = [json.loads(line) for line in f if line.strip()]

    if max_samples:
        raw_data = raw_data[:max_samples]

    # Deduplicate by instruction
    seen = set()
    deduped = []
    for item in raw_data:
        key = item["instruction"].strip().lower()
        if key not in seen:
            seen.add(key)
            deduped.append(item)

    # Format
    formatter = format_alpaca if template == "alpaca" else format_chatml
    formatted = [formatter(item) for item in deduped]

    # Create dataset and split
    dataset = Dataset.from_list(formatted)

    # First split off test
    train_test = dataset.train_test_split(test_size=test_size, seed=seed)

    # Then split train into train + validation
    train_val = train_test["train"].train_test_split(
        test_size=val_size / (1 - test_size), seed=seed
    )

    return DatasetDict({
        "train": train_val["train"],
        "validation": train_val["test"],
        "test": train_test["test"],
    })


def get_dataset_stats(dataset_dict: DatasetDict) -> dict:
    """Get statistics about the dataset splits.

    Args:
        dataset_dict: The formatted DatasetDict.

    Returns:
        Dictionary with split sizes and average text lengths.
    """
    stats = {}
    for split_name, split_data in dataset_dict.items():
        texts = split_data["text"]
        avg_len = sum(len(t) for t in texts) / len(texts) if texts else 0
        stats[split_name] = {
            "num_examples": len(split_data),
            "avg_text_length": int(avg_len),
            "max_text_length": max(len(t) for t in texts) if texts else 0,
        }
    return stats
