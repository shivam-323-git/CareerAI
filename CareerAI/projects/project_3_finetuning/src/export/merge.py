"""
TuneLab — Adapter Merge & Export

Merges trained LoRA adapter weights back into the base model
and exports to various formats for deployment:
- FP16 HuggingFace format (for API serving)
- GGUF quantized (for local inference via llama.cpp)
"""

from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


def merge_adapter(
    base_model_name: str,
    adapter_path: str,
    output_dir: str = "outputs/merged",
):
    """Merge LoRA adapter weights into the base model.

    Creates a standalone FP16 model that can be loaded without PEFT.

    Args:
        base_model_name: HuggingFace model identifier.
        adapter_path: Path to the trained LoRA adapter directory.
        output_dir: Directory to save the merged model.
    """
    print(f"🔗 Merging adapter from {adapter_path} into {base_model_name}")

    # Load base model
    model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
    )

    # Load and merge adapter
    model = PeftModel.from_pretrained(model, adapter_path)
    model = model.merge_and_unload()

    # Save merged model
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    model.save_pretrained(str(output_path))

    # Save tokenizer alongside
    tokenizer = AutoTokenizer.from_pretrained(base_model_name)
    tokenizer.save_pretrained(str(output_path))

    print(f"✅ Merged model saved to: {output_path}")
    return str(output_path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TuneLab — Merge LoRA Adapter")
    parser.add_argument("--base-model", type=str, required=True)
    parser.add_argument("--adapter-path", type=str, required=True)
    parser.add_argument("--output-dir", type=str, default="outputs/merged")
    args = parser.parse_args()

    merge_adapter(args.base_model, args.adapter_path, args.output_dir)
