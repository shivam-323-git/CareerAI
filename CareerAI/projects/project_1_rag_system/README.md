# IntelliRAG — Production-Grade RAG System with Evaluation Pipeline

> A production-ready Retrieval-Augmented Generation system featuring hybrid search (BM25 + semantic), cross-encoder re-ranking, hallucination guardrails, and an automated RAGAS evaluation pipeline.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green)
![LangChain](https://img.shields.io/badge/LangChain-0.2+-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 What This Project Demonstrates

| Skill | Implementation |
|---|---|
| **RAG Architecture** | End-to-end pipeline from document ingestion to evaluated response |
| **Hybrid Search** | BM25 keyword + semantic vector search combined for maximum recall |
| **Re-Ranking** | Cross-encoder re-ranking (Cohere Rerank v3) for precision |
| **Guardrails** | Hallucination detection, citation enforcement, confidence scoring |
| **Evaluation** | Automated RAGAS pipeline measuring faithfulness, relevance, context precision |
| **Observability** | Langfuse integration for tracing every query, measuring latency & cost |
| **Production Patterns** | Caching, rate limiting, error handling, Docker deployment |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    📥 Data Ingestion                        │
│  Document Upload → Smart Chunking → Embedding → pgvector   │
├─────────────────────────────────────────────────────────────┤
│                    🔍 Retrieval Engine                      │
│  Query → BM25 + Semantic → Re-Ranking (MMR) → Top-K Chunks │
├─────────────────────────────────────────────────────────────┤
│                    🤖 Generation Layer                      │
│  Context + Prompt → LLM → Guardrails → Response + Citations │
├─────────────────────────────────────────────────────────────┤
│                    📊 Evaluation Pipeline                   │
│  RAGAS (Faithfulness, Relevance, Context Precision) + Logs  │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
intellirag/
├── src/
│   ├── __init__.py
│   ├── config.py              # Environment and settings management
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── loader.py          # Document loaders (PDF, MD, Web)
│   │   ├── chunker.py         # Smart chunking strategies
│   │   └── embedder.py        # Embedding generation
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── vector_store.py    # pgvector / Pinecone integration
│   │   ├── bm25_store.py      # BM25 sparse retrieval
│   │   ├── hybrid_search.py   # Hybrid search orchestrator
│   │   └── reranker.py        # Cross-encoder re-ranking
│   ├── generation/
│   │   ├── __init__.py
│   │   ├── llm_client.py      # LLM API client (OpenAI / Anthropic)
│   │   ├── prompts.py         # Prompt templates
│   │   └── guardrails.py      # Hallucination detection & filtering
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── ragas_eval.py      # RAGAS evaluation runner
│   │   └── test_sets.py       # Curated Q&A test sets
│   └── api/
│       ├── __init__.py
│       ├── main.py            # FastAPI application
│       └── routes.py          # API endpoints
├── dashboard/
│   └── app.py                 # Streamlit monitoring dashboard
├── tests/
│   ├── test_ingestion.py
│   ├── test_retrieval.py
│   └── test_generation.py
├── data/
│   └── sample_docs/           # Sample documents for demo
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- OpenAI API key (or Anthropic)
- Cohere API key (for re-ranking)

### Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/intellirag.git
cd intellirag

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Start PostgreSQL with pgvector
docker-compose up -d postgres

# Run the API server
uvicorn src.api.main:app --reload --port 8000

# In a separate terminal, run the dashboard
streamlit run dashboard/app.py
```

---

## 📊 Evaluation Results

| Metric | Score | Target |
|---|---|---|
| Context Recall | — | > 85% |
| Faithfulness | — | > 95% |
| Answer Relevance | — | > 80% |
| p95 Latency | — | < 1.5s |
| Cost per 1K Queries | — | < $1.50 |

*Results will be populated after evaluation runs.*

---

## 🛠️ Key Design Decisions

1. **pgvector over Pinecone** — Zero cost, SQL integration, metadata filtering built-in
2. **Hybrid Search** — BM25 catches exact keyword matches that semantic search misses
3. **Cross-Encoder Re-ranking** — Dramatically improves precision at minimal latency cost
4. **RAGAS over manual eval** — Automated, reproducible, CI-integrated evaluation
5. **Langfuse over print logging** — Production-grade observability with cost tracking

---

## 📜 License

MIT License
