"""
TuneLab — QLoRA Fine-Tuning Training Script

Main training script for fine-tuning open-source LLMs using QLoRA.
Handles model loading with 4-bit quantization, LoRA adapter setup,
SFT training via Hugging Face TRL, and adapter checkpoint saving.

Usage:
    python -m src.training.train --config src/training/config.yaml
"""

import argparse
from pathlib import Path

import torch
import yaml
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from trl import SFTTrainer
import wandb

from src.data.format import load_and_format_dataset, get_dataset_stats


def load_config(config_path: str) -> dict:
    """Load training configuration from YAML file."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def setup_quantization(config: dict) -> BitsAndBytesConfig:
    """Configure 4-bit quantization for QLoRA."""
    quant_cfg = config["quantization"]
    return BitsAndBytesConfig(
        load_in_4bit=quant_cfg["load_in_4bit"],
        bnb_4bit_quant_type=quant_cfg["bnb_4bit_quant_type"],
        bnb_4bit_compute_dtype=getattr(torch, quant_cfg["bnb_4bit_compute_dtype"]),
        bnb_4bit_use_double_quant=quant_cfg["bnb_4bit_use_double_quant"],
    )


def setup_lora(config: dict) -> LoraConfig:
    """Configure LoRA adapter parameters."""
    lora_cfg = config["lora"]
    return LoraConfig(
        r=lora_cfg["r"],
        lora_alpha=lora_cfg["lora_alpha"],
        lora_dropout=lora_cfg["lora_dropout"],
        target_modules=lora_cfg["target_modules"],
        task_type=lora_cfg["task_type"],
        bias=lora_cfg["bias"],
    )


def train(config_path: str):
    """Run the full QLoRA fine-tuning pipeline.

    Args:
        config_path: Path to the YAML configuration file.
    """
    config = load_config(config_path)
    model_cfg = config["model"]
    train_cfg = config["training"]
    dataset_cfg = config["dataset"]
    wandb_cfg = config["wandb"]

    # --- Initialize W&B ---
    wandb.init(
        project=wandb_cfg["project"],
        name=wandb_cfg["run_name"],
        tags=wandb_cfg["tags"],
    )

    print(f"🚀 Loading model: {model_cfg['name']}")

    # --- Load Tokenizer ---
    tokenizer = AutoTokenizer.from_pretrained(
        model_cfg["name"],
        trust_remote_code=True,
    )
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    # --- Load Model with Quantization ---
    bnb_config = setup_quantization(config)

    model = AutoModelForCausalLM.from_pretrained(
        model_cfg["name"],
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )

    model = prepare_model_for_kbit_training(model)

    # --- Apply LoRA ---
    lora_config = setup_lora(config)
    model = get_peft_model(model, lora_config)

    # Print trainable parameters
    trainable, total = model.get_nb_trainable_parameters()
    print(f"📊 Trainable parameters: {trainable:,} / {total:,} ({100 * trainable / total:.2f}%)")

    # --- Load Dataset ---
    print(f"📂 Loading dataset from: {dataset_cfg['train_file']}")
    dataset = load_and_format_dataset(
        data_path=dataset_cfg["train_file"],
        template=dataset_cfg["prompt_template"],
        max_samples=dataset_cfg.get("max_samples"),
    )

    stats = get_dataset_stats(dataset)
    print(f"📊 Dataset stats: {stats}")

    # --- Training Arguments ---
    training_args = TrainingArguments(
        output_dir=train_cfg["output_dir"],
        num_train_epochs=train_cfg["num_train_epochs"],
        per_device_train_batch_size=train_cfg["per_device_train_batch_size"],
        per_device_eval_batch_size=train_cfg["per_device_eval_batch_size"],
        gradient_accumulation_steps=train_cfg["gradient_accumulation_steps"],
        learning_rate=train_cfg["learning_rate"],
        weight_decay=train_cfg["weight_decay"],
        warmup_ratio=train_cfg["warmup_ratio"],
        lr_scheduler_type=train_cfg["lr_scheduler_type"],
        max_grad_norm=train_cfg["max_grad_norm"],
        fp16=train_cfg["fp16"],
        bf16=train_cfg["bf16"],
        logging_steps=train_cfg["logging_steps"],
        save_steps=train_cfg["save_steps"],
        eval_steps=train_cfg["eval_steps"],
        save_total_limit=train_cfg["save_total_limit"],
        evaluation_strategy=train_cfg["evaluation_strategy"],
        report_to=train_cfg["report_to"],
        optim=train_cfg["optim"],
        gradient_checkpointing=train_cfg["gradient_checkpointing"],
    )

    # --- SFT Trainer ---
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        args=training_args,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        dataset_text_field="text",
        max_seq_length=train_cfg["max_seq_length"],
        packing=False,
    )

    # --- Train ---
    print("🏋️ Starting training...")
    trainer.train()

    # --- Save ---
    output_dir = Path(train_cfg["output_dir"]) / "final_adapter"
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    print(f"✅ Training complete! Adapter saved to: {output_dir}")
    wandb.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TuneLab — QLoRA Fine-Tuning")
    parser.add_argument("--config", type=str, default="src/training/config.yaml")
    args = parser.parse_args()
    train(args.config)
