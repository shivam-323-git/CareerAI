# Interview Preparation Hub

## Interview Readiness Score: ❓ (Not Yet Assessed)

---

## The Decision Matrix — Must-Know Trade-Offs

### 1. RAG vs Fine-Tuning vs Both

| Factor | RAG | Fine-Tuning | Both |
|---|---|---|---|
| **Best When** | Need up-to-date or proprietary data | Need consistent style/format/domain knowledge | Need both current data AND domain-specific behavior |
| **Latency** | Higher (retrieval + generation) | Lower (single pass) | Highest |
| **Cost** | Embedding storage + retrieval | Training compute (one-time) | Both costs |
| **Data Needs** | Document corpus (any size) | Curated instruction dataset (1K-100K examples) | Both |
| **Hallucination** | Lower (grounded in docs) | Can still hallucinate | Lowest |
| **Maintenance** | Update docs anytime | Retrain periodically | Both |

**Interview Answer Framework:**
> "I'd choose RAG when the user needs access to dynamic or proprietary data that changes frequently. Fine-tuning is better when I need the model to consistently behave in a domain-specific way — like adopting a specific tone, format, or specialized reasoning pattern. In practice, the best production systems often combine both: fine-tune for behavior, RAG for knowledge."

---

### 2. Small Model vs Large Model

| Factor | Small (7B-13B) | Large (70B+) | Frontier (GPT-4o/Claude) |
|---|---|---|---|
| **Latency** | ~50-200ms | ~500ms-2s | ~1-5s |
| **Cost** | $0.01-0.05/1K tokens | $0.10-0.50/1K tokens | $0.50-5.00/1K tokens |
| **Quality** | Good for focused tasks | Near-frontier for many tasks | Best general reasoning |
| **Deployment** | Single GPU | Multi-GPU | API only |
| **Best For** | High-volume, focused tasks | Complex reasoning, lower volume | Prototyping, highest quality needs |

**Model Routing Strategy:** Use a small classifier to route easy queries to small models and hard queries to large models. This can cut costs 60-80% with <5% quality loss.

---

### 3. Vector DB Selection

| DB | Best For | Managed? | Scale | Unique Strength |
|---|---|---|---|---|
| **Pinecone** | Production, zero-ops | ✅ Fully | Billions | Easiest to deploy |
| **pgvector** | PostgreSQL shops | Self/managed | Millions | SQL integration |
| **FAISS** | Research, local | Self | Billions | Fastest local search |
| **Weaviate** | Hybrid search | Both | Billions | Built-in BM25 + vector |
| **Chroma** | Prototyping | Self | Thousands | Simplest API |

---

### 4-7. Additional Trade-Offs (To be expanded during prep)

- [ ] Closed-source vs open-source LLMs
- [ ] Evaluation strategies in production
- [ ] Agent vs deterministic workflow
- [ ] Guardrails design patterns

---

## Foundational Papers — Reading Tracker

| # | Paper | Year | Status | Key Takeaway |
|---|---|---|---|---|
| 1 | Attention Is All You Need | 2017 | [ ] Not Read | — |
| 2 | LoRA: Low-Rank Adaptation | 2021 | [ ] Not Read | — |
| 3 | Retrieval-Augmented Generation | 2020 | [ ] Not Read | — |
| 4 | Direct Preference Optimization (DPO) | 2023 | [ ] Not Read | — |
| 5 | ReAct: Synergizing Reasoning and Acting | 2022 | [ ] Not Read | — |
| 6 | Chain-of-Thought Prompting | 2022 | [ ] Not Read | — |
| 7 | FlashAttention | 2022 | [ ] Not Read | — |

---

## STAR Stories — Behavioral Prep

Prepare 8 stories using the **Situation → Task → Action → Result** framework:

| # | Theme | Story | Status |
|---|---|---|---|
| 1 | Technical Leadership | — | [ ] Not Prepared |
| 2 | Debugging Under Pressure | — | [ ] Not Prepared |
| 3 | Disagreement With Team | — | [ ] Not Prepared |
| 4 | Shipped Under Tight Deadline | — | [ ] Not Prepared |
| 5 | Failed Project / Learning | — | [ ] Not Prepared |
| 6 | Cross-Team Collaboration | — | [ ] Not Prepared |
| 7 | Mentoring / Teaching | — | [ ] Not Prepared |
| 8 | Impact on Business Metrics | — | [ ] Not Prepared |

---

## System Design Practice — Tracker

Practice these 10 AI system design problems:

| # | Problem | Status | Key Trade-Off |
|---|---|---|---|
| 1 | Design an enterprise RAG system | [ ] | Retrieval accuracy vs latency |
| 2 | Design an AI-powered customer support agent | [ ] | Automation vs human escalation |
| 3 | Design an inference serving system (multi-model) | [ ] | Cost vs latency vs quality |
| 4 | Design a document processing pipeline | [ ] | Accuracy vs throughput |
| 5 | Design an AI code review system | [ ] | Precision vs recall of issues |
| 6 | Design a content moderation system | [ ] | False positives vs false negatives |
| 7 | Design a recommendation engine with LLMs | [ ] | Personalization vs cold start |
| 8 | Design an AI-powered search engine | [ ] | Relevance vs speed |
| 9 | Design a real-time translation system | [ ] | Quality vs latency |
| 10 | Design an autonomous agent for data analysis | [ ] | Autonomy vs safety |

---

*Last Updated: 2026-07-02*
