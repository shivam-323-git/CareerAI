# TuneLab — LLM Fine-Tuning Pipeline with Evaluation

## 1. Project Overview & Mission
API wrappers can't customize model behavior, tone, style, or specific domains without massive context window bloat and runaway costs. Fine-tuning open-source models allows companies to own their models, run them cheaper, lower latency, and protect sensitive data.

**TuneLab** is a reusable fine-tuning pipeline designed for open-source LLMs (LLaMA 3, Mistral, Gemma). It covers data curation, training configuration with QLoRA/PEFT, experiment tracking, quantitative base-vs-fine-tuned model evaluations, and final model quantization (GGUF) for production deployment.

---

## 2. Pipeline Architecture

```mermaid
flowchart TD
    subgraph RawData["📥 Data Curation Pass"]
        A["Raw Data Sources\n(JSON, CSV, DBs)"] --> B["Data Cleaning & De-duplication"]
        B --> C["Prompt Formatting\n(Alpaca / ChatML)"]
        C --> D["Train / Val / Test Split"]
    end

    subgraph Training["⚙️ Fine-Tuning Engine (QLoRA)"]
        D --> E["Quantization Config\n(4-bit NF4)"]
        E --> F["PEFT Config\n(LoRA target modules: q, v, k, o, gate, up, down)"]
        F --> G["Supervised Fine-Tuning\n(SFTTrainer - Hugging Face TRL)"]
    end

    subgraph Monitoring["📊 Experiment Tracking"]
        G --> H["Weights & Biases\n(Loss, Learning Rate, Memory)"]
    end

    subgraph Eval["📉 Evaluation & Merge Suite"]
        G --> I["Save Adapter Weights"]
        I --> J["Evaluation Engine\n(Loss, ROUGE, LLM-as-a-Judge)"]
        I --> K["Merge Weights\n(Adapter + Base Model)"]
        K --> L["Quantization Export\n(llama.cpp GGUF / AWQ)"]
    end

    style RawData fill:#1e1b4b,color:#c7d2fe,stroke:#4f46e5
    style Training fill:#172554,color:#bfdbfe,stroke:#3b82f6
    style Monitoring fill:#052e16,color:#bbf7d0,stroke:#22c55e
    style Eval fill:#451a03,color:#fed7aa,stroke:#f97316
```

---

## 3. Component Breakdown

### 3.1 Data Preparation Pipeline
- **Quality Filter:** Removes duplicate instruction pairs, tokenizes sequences, and filters out inputs exceeding target length (e.g., 2048 or 4048 tokens).
- **Format Standardization:** Converts raw data into Alpaca template style or ChatML format (necessary for conversational models).
- **Split:** Splitting data into 80% train, 10% validation, and 10% test sets to prevent training leakage.

### 3.2 Training Engine (QLoRA)
- **Quantization Configuration:** Loads base models (e.g., LLaMA-3-8B or Mistral-7B) in 4-bit precision using `BitsAndBytesConfig` (NF4 quantization type) to run on standard consumer GPUs (e.g., single RTX 3090/4090 or A10G).
- **LoRA Configuration:** Focuses updates only on attention projections (`q_proj`, `k_proj`, `v_proj`, `o_proj`) and feed-forward layers (`gate_proj`, `up_proj`, `down_proj`) to maximize adapter capacity.
- **PEFT Setup:** Employs Parameter-Efficient Fine-Tuning (PEFT) library to freeze base weights and attach lightweight adapter layers.

### 3.3 Experiment Tracking
- **W&B Integration:** Integrates `Weights & Biases` to track loss curves, check GPU memory consumption, and record learning rate decay schedules.

### 3.4 Evaluation & Merging
- **Automated Benchmarking:** Compares target tasks of the base model vs. the fine-tuned model. Generates comparative metrics (e.g., ROUGE, BLEU, and LLM-as-a-Judge accuracy scores).
- **Merge Script:** Merges trained adapters back into FP16 base model weights for deployment.
- **Quantization (llama.cpp):** Converts merged FP16 models into GGUF format (Q4_K_M, Q8_0) for local execution, or GPTQ/AWQ formats for high-throughput production servers.

---

## 4. Tech Stack & Directory Structure

### Tech Stack
- **Frameworks:** PyTorch, Hugging Face (Transformers, PEFT, TRL, Accelerate)
- **Quantization:** bitsandbytes, llama.cpp
- **Experiment Tracking:** Weights & Biases
- **Evaluation:** Scikit-learn, custom evaluation runner

### Hardware Requirements
- **Minimum:** 1x 24GB VRAM GPU (RTX 3090/4090, A10G) for 7B/8B models using QLoRA.
- **Recommended:** 1x 80GB VRAM GPU (A100, H100) for faster training, full parameter tuning, or larger datasets.

### Directory Structure
```
tunelab/
├── src/
│   ├── data/                 # Cleaning, formatting, tokenization
│   │   ├── clean.py
│   │   └── format.py
│   ├── training/             # Trainer scripts, hyperparameter configs
│   │   ├── train.py
│   │   └── config.yaml
│   ├── eval/                 # Evaluation scripts & test prompts
│   │   └── evaluate.py
│   └── export/               # Merge and quantization scripts
│       ├── merge.py
│       └── quantize.sh
├── notebooks/                # Exploratory data analysis notebooks
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 5. Success Metrics
- **Validation Loss:** Smoothly declining curve; zero signs of over-fitting.
- **Task Accuracy:** > 15% increase in task accuracy vs. base un-tuned model.
- **Inference Latency:** < 50ms per token generated using quantized GGUF/AWQ engines.
- **GPU Efficiency:** Pipeline runs successfully under 20GB VRAM, enabling low-cost execution.
