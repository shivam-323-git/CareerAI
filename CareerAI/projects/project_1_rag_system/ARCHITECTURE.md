# IntelliRAG — Production-Grade RAG System with Evaluation Pipeline

## 1. Project Overview & Mission
Most developers build basic "Chat with PDF" wrappers using standard templates. These wrappers fail in production due to chunking issues, low retrieval precision, hallucination, latency, and a complete lack of performance measurement.

The mission of **IntelliRAG** is to demonstrate a production-grade Retrieval-Augmented Generation (RAG) system with a built-in automated evaluation pipeline. It showcases how to design, build, measure, and optimize an enterprise-scale knowledge retrieval system.

---

## 2. System Architecture

```mermaid
flowchart TB
    subgraph Ingestion["📥 Data Ingestion (Async Pipeline)"]
        A["Document Sources\n(PDF, Markdown, Web)"] --> B["Smart Document Loader\n(Structured Parser)"]
        B --> C["Hierarchical / Semantic Chunking"]
        C --> D["Embedding Generation\n(text-embedding-3-small)"]
        D --> E[("Vector Store\n(pgvector / Pinecone)")]
    end
    
    subgraph Retrieval["🔍 Advanced Retrieval Engine"]
        F["User Query"] --> G["Hybrid Search\n(BM25 Keyword + Semantic)"]
        E --> G
        G --> H["Cross-Encoder Re-Ranking\n(cohere-rerank-v3)"]
        H --> I["Maximal Marginal Relevance\n(MMR for Diversity)"]
        I --> J["Context Compression / Formatting"]
    end
    
    subgraph Generation["🤖 Generation & Guardrails"]
        J --> K["LLM API\n(Claude 3.5 Sonnet / GPT-4o)"]
        K --> L["Guardrails Layer\n(Hallucination Filter)"]
        L --> M["Response Output with Citations"]
    end
    
    subgraph Evaluation["📊 Automated Evaluation Pipeline"]
        M --> N["RAGAS Evaluator\n(Faithfulness, Context Recall)"]
        N --> O["Observability & Dashboard\n(Langfuse + Streamlit)"]
    end
    
    style Ingestion fill:#1e1b4b,color:#c7d2fe,stroke:#4f46e5
    style Retrieval fill:#172554,color:#bfdbfe,stroke:#3b82f6
    style Generation fill:#052e16,color:#bbf7d0,stroke:#22c55e
    style Evaluation fill:#451a03,color:#fed7aa,stroke:#f97316
```

---

## 3. Component Breakdown

### 3.1 Data Ingestion Pipeline
- **Document Loading:** Leverages `Unstructured` and `PyPDF` to parse text while maintaining table structures and hierarchy.
- **Smart Chunking:** Employs **Recursive Character Text Splitter** (parent-child chunking) with a parent size of 1000 tokens and child size of 200 tokens to preserve context during retrieval.
- **Embeddings:** Generates embeddings using `text-embedding-3-small` (1536 dimensions) for standard retrieval or `cohere-embed-v3` for advanced setups.

### 3.2 Vector Store Layer
- **Storage:** Implements `pgvector` inside a PostgreSQL database or uses `Pinecone` for a managed serverless architecture.
- **Metadata Tagging:** Automatically injects metadata (source, chunk ID, document type, timestamps) to allow structured pre-filtering during queries.

### 3.3 Advanced Retrieval Engine
- **Hybrid Search:** Combines sparse retrieval (`BM25`) and dense retrieval (embeddings) to capture both exact matches and semantic meaning.
- **Re-Ranking:** Feeds the top 25 retrieved chunks into a Cross-Encoder model (`cohere-rerank-v3`) to refine the top 5 chunks.
- **MMR:** Applies Maximal Marginal Relevance to eliminate redundant chunks and maximize token efficiency.

### 3.4 Generation & Guardrails
- **Prompt Architecture:** Strict system prompt enforcing zero hallucinations: *"If the answer is not found in the context, state 'I do not know'."*
- **Citation Engine:** Forces the LLM to return source IDs matching chunks (e.g., `[Doc 1, Page 4]`).
- **Guardrails:** Uses `NeMo Guardrails` or a custom LLM-as-a-Judge check to run self-consistency validations on the generated output.

### 3.5 Evaluation Pipeline
- **Framework:** Integrated with `RAGAS` (Retrieval Augmented Generation Assessment) to automate testing.
- **Metrics Tracked:**
  - *Faithfulness* (Are claims in the response supported by context?)
  - *Answer Relevance* (Does the response answer the user query?)
  - *Context Recall/Precision* (Did retrieval capture the correct target text?)
- **Observability:** Leverages `Langfuse` to trace every step, log latency, measure cost per query, and monitor token budget usage.

---

## 4. Tech Stack & Directory Structure

### Tech Stack
- **Backend Framework:** Python 3.11, FastAPI
- **LLM Orchestration:** LangChain / LlamaIndex
- **Vector Database:** PostgreSQL + `pgvector` (or Pinecone)
- **Evals:** RAGAS, Langfuse
- **Frontend Dashboard:** Streamlit

### Directory Structure
```
intellirag/
├── .github/workflows/        # CI/CD for evaluation runs
├── src/
│   ├── ingestion/            # Parsers, chunkers, embedding generators
│   │   ├── parser.py
│   │   └── embedder.py
│   ├── retrieval/            # Hybrid search, re-ranking logic
│   │   ├── search.py
│   │   └── reranker.py
│   ├── generation/           # Prompts, LLM client, guardrails
│   │   ├── llm_client.py
│   │   └── guard.py
│   ├── eval/                 # RAGAS test suites, evaluation scripts
│   │   └── evaluate.py
│   └── api.py                # FastAPI endpoints
├── dashboard/
│   └── app.py                # Streamlit monitoring dashboard
├── tests/
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 5. Implementation & Deployment Plan
1. **Local Setup:** Initialize dockerized PostgreSQL with pgvector.
2. **Ingestion Run:** Build scripts to ingest and chunk sample datasets (e.g., financial SEC filings or open tech documentation).
3. **Retrieval Tuning:** Benchmark BM25 vs. Dense vs. Hybrid using historical test sets.
4. **Deploy:** Deploy API to AWS ECS / GCP Cloud Run. Deploy Streamlit dashboard to Vercel or Streamlit Community Cloud.

---

## 6. Success Metrics
- **Context Recall:** > 85%
- **Faithfulness (No Hallucinations):** > 95%
- **p95 Latency:** < 1.5 seconds
- **Cost per 1000 Queries:** Under $1.50
