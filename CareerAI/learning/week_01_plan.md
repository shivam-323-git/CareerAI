# 📅 Week 1 Learning Plan — Foundation Sprint

**Week:** July 7–13, 2026  
**Phase:** 1 — Skills Arsenal  
**Focus:** Python Advanced Refresh + Transformer Architecture Deep Dive  
**Daily Commitment:** 4 hours/day (2h Python + 2h Transformers, tapering Python after Day 3)  
**Total Estimated Hours:** 14h Python (3 days × 2h + overflow) + 8h Transformers (4 days × 2h) = ~20h

---

> [!IMPORTANT]
> This is an **active learning plan** — not a reading list. Every session ends with code you wrote and questions you can answer from memory. If you can't answer the self-check questions without looking, revisit before moving on.

---

## Weekly Overview

| Day | Date | Track A (2h) | Track B (2h) |
|---|---|---|---|
| **Mon** | Jul 7 | 🐍 Python: Async/Await & Type Hints | 🧠 Transformers: Self-Attention Mechanism |
| **Tue** | Jul 8 | 🐍 Python: Advanced OOP & Decorators | 🧠 Transformers: Multi-Head Attention & Causal Masking |
| **Wed** | Jul 9 | 🐍 Python: Generators & Context Managers | 🧠 Transformers: Positional Encodings (RoPE) |
| **Thu** | Jul 10 | — | 🧠 Transformers: LayerNorm, RMSNorm, SwiGLU FFN |
| **Fri** | Jul 11 | 🔄 Review & gap-filling | 🔄 Build mini-Transformer from scratch |
| **Sat** | Jul 12 | 📝 Week 1 self-assessment quiz | 📝 Week 1 self-assessment quiz |
| **Sun** | Jul 13 | 🗓️ Plan Week 2 + rest | 🗓️ Plan Week 2 + rest |

---

## 🗓️ Day 1 — Monday, July 7

### Track A: Python — `async/await` & Type Hints (2h)

**Topics:**
- Event loop fundamentals — what `asyncio` actually does under the hood
- `async def`, `await`, `asyncio.gather()`, `asyncio.create_task()`
- `aiohttp` for async HTTP requests (critical for LLM API calls)
- Type hints: `typing` module — `Optional`, `Union`, `TypeVar`, `Generic`, `Protocol`
- `Pydantic` models — runtime validation with type hints (used everywhere in LLM tooling)

**Primary Resource:**
- [Real Python — Async IO in Python: A Complete Walkthrough](https://realpython.com/async-io-python/) — Read sections 1-4 (45 min)
- [Python docs — `typing` module](https://docs.python.org/3/library/typing.html) — Reference while coding (15 min skim)
- [Pydantic V2 docs — Getting Started](https://docs.pydantic.dev/latest/) — Models & validation (20 min)

**Hands-On Exercise (40 min):**
```
Build an async LLM API client:
1. Create a Pydantic model for LLM request/response (model, prompt, temperature, max_tokens)
2. Write an async function that sends N prompts concurrently using asyncio.gather()
3. Add proper type hints everywhere (return types, parameter types, generics)
4. Implement a rate limiter using asyncio.Semaphore (max 5 concurrent requests)
5. Add timeout handling with asyncio.wait_for()
6. Log wall-clock time and show speedup vs sequential execution

File: learning/exercises/day01_async_llm_client.py
```

**Self-Check Questions:**
1. What is the difference between `asyncio.gather()` and `asyncio.create_task()`? When would you use each?
2. Explain why `await asyncio.sleep(1)` yields control but `time.sleep(1)` blocks the event loop.
3. What's the difference between `Optional[str]` and `str | None`? When does each matter?
4. How does Pydantic's `BaseModel` differ from a plain `dataclass`? Why is Pydantic preferred in LLM tooling?
5. What happens if you call `await` on a function that isn't a coroutine?

**Estimated Time:** 2 hours

---

### Track B: Transformers — Self-Attention Mechanism (2h)

**Topics:**
- Intuition: Why attention? The failure of RNNs at long-range dependencies
- Query, Key, Value matrices — what each represents geometrically
- Scaled dot-product attention: `Attention(Q,K,V) = softmax(QK^T / √d_k)V`
- Why we scale by `√d_k` (gradient stability)
- Attention weights visualization — what the model is "looking at"

**Primary Resource:**
- [3Blue1Brown — Attention in Transformers, Visually Explained](https://www.youtube.com/watch?v=eMlx5fFNoYc) — Watch fully (26 min)
- [Andrej Karpathy — Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Watch 0:00–0:45:00 (self-attention section only) (45 min)

**Hands-On Exercise (45 min):**
```
Implement self-attention from scratch in PyTorch:
1. Create random Q, K, V tensors (batch=2, seq_len=8, d_model=64)
2. Compute scaled dot-product attention manually (no nn.Module)
3. Verify: attention weights sum to 1.0 across the key dimension
4. Visualize attention weights as a heatmap using matplotlib
5. Compare your output with torch.nn.functional.scaled_dot_product_attention()
6. Experiment: what happens when you remove the scaling factor?

File: learning/exercises/day01_self_attention.py
```

**Self-Check Questions:**
1. Why do we need three separate projections (Q, K, V) instead of just using the input directly?
2. What would happen to gradients if we didn't scale by `√d_k`? Why does this matter more as `d_k` grows?
3. If sequence length is `n` and dimension is `d`, what's the time complexity of computing attention? Why is this a problem?
4. In the attention weight matrix, what does `attention[i][j]` represent in plain English?

**Estimated Time:** 2 hours

---

## 🗓️ Day 2 — Tuesday, July 8

### Track A: Python — Advanced OOP & Decorators (2h)

**Topics:**
- Abstract Base Classes (`ABC`, `abstractmethod`) — enforcing interfaces
- `__init_subclass__`, `__class_getitem__` — metaprogramming hooks
- Multiple inheritance & MRO (`__mro__`, `super()` chain)
- Decorators: `functools.wraps`, parameterized decorators, class decorators
- `@property`, `__slots__`, `__repr__`, `__eq__`, `__hash__` — dunder methods that matter
- Real-world pattern: Plugin/Registry pattern using decorators (used in HuggingFace, LangChain)

**Primary Resource:**
- [Real Python — Python Decorators 101](https://realpython.com/primer-on-python-decorators/) — Full article (30 min)
- [Real Python — OOP in Python](https://realpython.com/python3-object-oriented-programming/) — ABC & inheritance sections (20 min)
- [ArjanCodes YouTube — The Ultimate Guide to Writing Classes in Python](https://www.youtube.com/watch?v=lX9UQp2NwTk) — (20 min)

**Hands-On Exercise (50 min):**
```
Build a decorator-based model registry (mimicking HuggingFace AutoModel pattern):
1. Create a @register_model("gpt2") decorator that registers model classes in a global dict
2. Implement a ModelRegistry class with get_model(name) -> BaseModel
3. Create 3 mock model classes with different configs, all inheriting from BaseModel (ABC)
4. Add a @retry(max_attempts=3, backoff=2.0) decorator with exponential backoff
5. Add a @timer decorator that logs execution time (use functools.wraps)
6. Stack multiple decorators on a single function and verify order of execution

File: learning/exercises/day02_model_registry.py
```

**Self-Check Questions:**
1. In what order do stacked decorators execute? If you write `@A @B @C def f()`, which decorator wraps first?
2. Why is `functools.wraps` important? What breaks without it?
3. What's the difference between `ABC` with `@abstractmethod` and just raising `NotImplementedError`? Why prefer ABC?
4. Explain Python's MRO (C3 linearization) — in a diamond inheritance, which parent's method gets called?
5. When would you use `__slots__` in a class? What trade-off does it make?

**Estimated Time:** 2 hours

---

### Track B: Transformers — Multi-Head Attention & Causal Masking (2h)

**Topics:**
- Multi-Head Attention: why multiple heads? (different "relationship types")
- Head splitting, parallel computation, concatenation, output projection
- Causal masking: preventing future token leakage in decoder-only models
- The causal mask as a lower-triangular matrix applied before softmax
- Masked self-attention vs cross-attention vs full self-attention

**Primary Resource:**
- [Andrej Karpathy — Let's build GPT](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Watch 0:45:00–1:20:00 (multi-head attention + masking section) (35 min)
- [Jay Alammar — The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) — Multi-head attention visuals (20 min)

**Hands-On Exercise (55 min):**
```
Implement Multi-Head Attention with causal masking in PyTorch:
1. Build a MultiHeadAttention nn.Module (d_model=512, n_heads=8)
2. Implement head splitting: reshape (batch, seq, d_model) -> (batch, n_heads, seq, d_head)
3. Apply scaled dot-product attention per head
4. Implement causal mask using torch.triu (upper triangular → fill with -inf)
5. Verify: token at position i can only attend to positions 0..i
6. Test: pass a sequence and print attention weights — confirm lower-triangular pattern
7. Compare output shapes and values with nn.MultiheadAttention (PyTorch built-in)

File: learning/exercises/day02_multihead_attention.py
```

**Self-Check Questions:**
1. If `d_model=512` and `n_heads=8`, what is `d_head`? Why must `d_model` be divisible by `n_heads`?
2. Why do we use `-inf` (not 0) in the causal mask before softmax? What would happen if we used 0?
3. What's the computational cost difference between single-head attention with `d=512` vs 8 heads with `d=64`?
4. In a decoder-only model like GPT, why is causal masking necessary during training but seemingly redundant during autoregressive generation?
5. What is the purpose of the final linear projection after concatenating all heads?

**Estimated Time:** 2 hours

---

## 🗓️ Day 3 — Wednesday, July 9

### Track A: Python — Generators & Context Managers (2h)

**Topics:**
- Generators: `yield`, `yield from`, generator expressions, lazy evaluation
- `send()`, `throw()`, `close()` — generator as coroutine (historical context for async)
- Memory efficiency: processing large datasets without loading into memory
- Context managers: `__enter__` / `__exit__`, `@contextmanager` decorator
- `contextlib`: `suppress`, `redirect_stdout`, `ExitStack`
- Real-world pattern: streaming LLM responses with generators

**Primary Resource:**
- [Real Python — Python Generators 101](https://realpython.com/introduction-to-python-generators/) — Full article (25 min)
- [Real Python — Context Managers and Python's with Statement](https://realpython.com/python-with-statement/) — Full article (25 min)
- [Python docs — contextlib](https://docs.python.org/3/library/contextlib.html) — Reference (10 min skim)

**Hands-On Exercise (50 min):**
```
Build a streaming LLM response processor:
1. Create a generator that simulates streaming tokens (yields one token at a time with delay)
2. Build a generator pipeline: tokenize -> filter_stopwords -> batch(n=5) -> format_output
3. Chain generators using yield from
4. Create a @timed_context context manager that logs entry/exit timestamps and duration
5. Create a ManagedResource context manager class with __enter__/__exit__ that:
   - Opens a file on enter
   - Tracks bytes written
   - Flushes and closes on exit (even if exception occurs)
6. Use contextlib.ExitStack to manage multiple resources dynamically

File: learning/exercises/day03_generators_contexts.py
```

**Self-Check Questions:**
1. What's the memory difference between `[x**2 for x in range(10_000_000)]` and `(x**2 for x in range(10_000_000))`?
2. Explain `yield from` — how does it differ from a simple `for item in gen: yield item`? (Hint: think about `send()` and exceptions)
3. Why does `__exit__` receive exception info as arguments? What happens if it returns `True`?
4. How would you use a generator to stream chunks from a large file without loading it into memory?
5. What's the advantage of `@contextmanager` over writing a class with `__enter__`/`__exit__`?

**Estimated Time:** 2 hours

---

### Track B: Transformers — Positional Encodings & RoPE (2h)

**Topics:**
- Why position matters: attention is permutation-invariant without positional info
- Sinusoidal positional encoding (original Transformer — "Attention Is All You Need")
- Learned positional embeddings (GPT-2 style)
- Rotary Position Embeddings (RoPE) — the modern standard (LLaMA, GPT-NeoX, Mistral)
  - Core idea: encode position as rotation in 2D subspaces
  - How RoPE encodes relative position through dot products
  - Why RoPE generalizes better to longer sequences

**Primary Resource:**
- [Andrej Karpathy — Let's build GPT](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Positional encoding section (~10 min, revisit)
- [EleutherAI Blog — Rotary Embeddings: A Relative Revolution](https://blog.eleuther.ai/rotary-embeddings/) — Full article (30 min, dense but essential)
- [3Blue1Brown — Attention in Transformers](https://www.youtube.com/watch?v=eMlx5fFNoYc) — Revisit positional encoding section (10 min)

**Hands-On Exercise (55 min):**
```
Implement and compare positional encodings:
1. Implement sinusoidal positional encoding (from "Attention Is All You Need")
   - PE(pos, 2i) = sin(pos / 10000^(2i/d_model))
   - PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))
2. Visualize as a heatmap: x-axis = dimension, y-axis = position
3. Implement RoPE (Rotary Position Embeddings):
   - Create rotation matrices for each position
   - Apply rotation to Q and K tensors
   - Show that dot(RoPE(q, pos_m), RoPE(k, pos_n)) depends only on (m-n)
4. Compare: run attention with sinusoidal vs RoPE encodings
   - Use seq_len=128, d_model=64
   - Plot how attention patterns differ

File: learning/exercises/day03_positional_encodings.py
```

**Self-Check Questions:**
1. Why is self-attention permutation-invariant without positional encodings? Prove it with the attention formula.
2. What's the key advantage of RoPE over learned positional embeddings for handling longer sequences at inference?
3. In RoPE, how does rotating Q and K vectors in 2D subspaces encode *relative* position?
4. Why do sinusoidal encodings use both sin and cos at each frequency? What information does each provide?

**Estimated Time:** 2 hours

---

## 🗓️ Day 4 — Thursday, July 10

### Track B: Transformers — RMSNorm, SwiGLU FFN, Full Block Assembly (2h)

**Topics:**
- Layer Normalization — why we normalize, where it goes (pre-norm vs post-norm)
- RMSNorm vs LayerNorm — removing the mean centering (faster, used in LLaMA, Mistral)
- Feed-Forward Network (FFN) in Transformers — the "thinking" layer
- SwiGLU activation — `SwiGLU(x) = Swish(xW₁) ⊙ (xW₂)` (used in modern LLMs)
- Residual connections — why they're critical for deep networks
- Full Transformer decoder block assembly: masked attention → residual → RMSNorm → FFN → residual → RMSNorm

**Primary Resource:**
- [Andrej Karpathy — Let's build GPT](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Watch 1:20:00 to end (FFN, LayerNorm, residual connections) (40 min)
- [Original RMSNorm Paper — "Root Mean Square Layer Normalization"](https://arxiv.org/abs/1910.07467) — Read abstract + Section 3 (15 min)
- [LLaMA Paper — Section 2.1-2.3](https://arxiv.org/abs/2302.13971) — RMSNorm + SwiGLU architecture choices (10 min)

**Hands-On Exercise (55 min):**
```
Build a complete Transformer decoder block:
1. Implement RMSNorm manually (no torch.nn.LayerNorm):
   - RMSNorm(x) = x / RMS(x) * γ, where RMS(x) = sqrt(mean(x²) + ε)
   - Compare output with standard LayerNorm — show they differ
2. Implement SwiGLU FFN:
   - SwiGLU(x, W1, W2, W3) = (Swish(xW1) ⊙ xW2) W3
   - Compare with standard ReLU FFN — plot activation shapes
3. Assemble a full TransformerBlock nn.Module:
   - Pre-norm architecture: x + Attention(RMSNorm(x))
   - x + FFN(RMSNorm(x))
   - Include residual connections
4. Stack 4 blocks, add token embeddings + RoPE + final RMSNorm + output projection
5. Forward pass a batch of token IDs and verify output shape = (batch, seq_len, vocab_size)

File: learning/exercises/day04_transformer_block.py
```

**Self-Check Questions:**
1. What's the mathematical difference between LayerNorm and RMSNorm? Why is removing the mean centering acceptable?
2. In pre-norm architecture, the normalization comes *before* attention/FFN. Why is this better than post-norm for deep networks?
3. Why does the FFN use a hidden dimension that's typically 4x the model dimension? What's the SwiGLU modification?
4. What would happen to a 50-layer Transformer without residual connections? Explain in terms of gradient flow.
5. In `SwiGLU(x) = Swish(xW₁) ⊙ (xW₂)`, what is the ⊙ operator doing and why does the gating mechanism help?

**Estimated Time:** 2 hours

---

## 🗓️ Day 5 — Friday, July 11

### Full Integration: Build a Mini-GPT From Scratch (4h)

**Topics:**
- Combining everything from Days 1-4 into a working model
- Training loop basics in PyTorch
- Character-level vs BPE tokenization (conceptual)
- Loss computation with cross-entropy
- Generating text autoregressively

**Primary Resource:**
- [Andrej Karpathy — Let's build GPT](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Full rewatch at 1.5x speed, coding alongside (2h)
- [Andrej Karpathy — makemore series](https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ) — Episodes 1-2 for character-level language modeling context (optional, if time permits)

**Hands-On Exercise (4h — the entire day):**
```
Build nanoGPT from scratch (NOT copy-pasting Karpathy's code):
1. Use YOUR implementations from Days 1-4:
   - Self-attention (Day 1)
   - Multi-head attention + causal masking (Day 2)
   - RoPE positional encodings (Day 3)
   - RMSNorm + SwiGLU FFN + TransformerBlock (Day 4)
2. Add:
   - Token embedding layer + output projection (weight tying)
   - Stack 6 TransformerBlock layers
   - Character-level tokenizer on a small text corpus (Shakespeare works)
3. Training:
   - Cross-entropy loss on next-token prediction
   - AdamW optimizer, lr=3e-4
   - Train for 5000 steps on the tiny Shakespeare dataset
   - Log loss every 100 steps — plot training curve
4. Generation:
   - Implement autoregressive generation with temperature sampling
   - Generate 500 characters and evaluate quality
5. Experiment:
   - Compare: with RoPE vs without positional encoding
   - Compare: RMSNorm vs LayerNorm — any difference in loss?
   - Compare: SwiGLU vs ReLU FFN — any difference in loss?

File: learning/exercises/day05_mini_gpt.py
Dataset: Download tiny Shakespeare from https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt
```

**Self-Check Questions:**
1. Why do we tie the token embedding weights with the output projection layer? What assumption does this make?
2. During autoregressive generation, why do we only use the logits from the *last* position?
3. What is "temperature" in sampling? What happens at temperature=0.0 vs temperature=2.0?
4. Why does the training loss plateau? What would you change to get lower loss (more layers, more data, longer sequences)?
5. If you remove positional encodings entirely, can the model still learn anything? What specifically breaks?

**Estimated Time:** 4 hours

---

## 🗓️ Day 6 — Saturday, July 12

### Week 1 Self-Assessment (2-3h)

**Part 1: Python Assessment (1h)**

Complete these without looking at documentation:

1. **Async Challenge:** Write an async web scraper that fetches 10 URLs concurrently with a semaphore limit of 3. Include proper error handling and type hints.

2. **Decorator Challenge:** Write a `@cache_with_ttl(seconds=60)` decorator that caches function results with time-based expiration. Use proper typing.

3. **Generator Challenge:** Write a generator that reads a 1GB CSV file line-by-line, yields only rows where column 3 > 100, and batches results into groups of 50.

4. **OOP Challenge:** Design a plugin system where new model backends can be registered via `@register_backend("name")` and instantiated via `BackendFactory.create("name", **config)`.

**Part 2: Transformer Assessment (1h)**

Without looking at code or notes, write out:

1. The complete scaled dot-product attention formula and explain every term.
2. Draw (on paper or digitally) the full architecture of a single Transformer decoder block with pre-norm, labeling: RMSNorm, Multi-Head Attention, Causal Mask, RoPE, SwiGLU FFN, Residual connections.
3. Explain to an imaginary interviewer: "Why does modern architecture use RMSNorm instead of LayerNorm, RoPE instead of sinusoidal, and SwiGLU instead of ReLU?"
4. Calculate: If `d_model=4096`, `n_heads=32`, `seq_len=2048`, `batch_size=4` — what's the shape of the attention weight matrix per head? How much memory does it consume in FP16?

**Part 3: Gap Analysis (30 min)**

Rate yourself on each topic (1-5):
- [ ] async/await — Can I build concurrent API clients from memory?
- [ ] Type hints — Can I use Generics, Protocol, TypeVar fluently?
- [ ] Decorators — Can I write parameterized decorators with wraps?
- [ ] Generators — Can I build streaming data pipelines?
- [ ] Context managers — Can I manage resources safely?
- [ ] Self-attention — Can I implement and explain the math?
- [ ] Multi-head attention — Can I implement head splitting and masking?
- [ ] Positional encodings — Can I explain and implement RoPE?
- [ ] Normalization — Can I implement RMSNorm and explain the trade-off?
- [ ] SwiGLU FFN — Can I implement and explain the gating mechanism?
- [ ] Full block assembly — Can I build a Transformer block from scratch?

→ **Any score below 4:** Revisit that topic before Week 2.

**File:** `learning/exercises/day06_self_assessment.py`

**Estimated Time:** 2-3 hours

---

## 🗓️ Day 7 — Sunday, July 13

### Rest + Week 2 Preparation (1h light)

- Review any topics scored below 4 in the self-assessment
- Read Week 2 plan (PyTorch deep dive + RAG/Fine-Tuning introduction)
- Organize exercise files and add docstrings
- Optional: Read the "Attention Is All You Need" paper abstract + Sections 3.1-3.3

---

## 📁 Exercise File Structure

```
learning/
├── week_01_plan.md                          ← This file
├── exercises/
│   ├── day01_async_llm_client.py
│   ├── day01_self_attention.py
│   ├── day02_model_registry.py
│   ├── day02_multihead_attention.py
│   ├── day03_generators_contexts.py
│   ├── day03_positional_encodings.py
│   ├── day04_transformer_block.py
│   ├── day05_mini_gpt.py
│   └── day06_self_assessment.py
└── data/
    └── tinyshakespeare.txt                  ← Download for Day 5
```

---

## 📚 Resource Summary

| Resource | Type | Used On | URL |
|---|---|---|---|
| 3Blue1Brown — Attention in Transformers | Video (26 min) | Day 1, 3 | [youtube.com](https://www.youtube.com/watch?v=eMlx5fFNoYc) |
| Andrej Karpathy — Let's build GPT | Video (2h) | Day 1-5 | [youtube.com](https://www.youtube.com/watch?v=kCc8FmEb1nY) |
| Jay Alammar — The Illustrated Transformer | Article | Day 2 | [jalammar.github.io](https://jalammar.github.io/illustrated-transformer/) |
| EleutherAI — Rotary Embeddings | Blog | Day 3 | [blog.eleuther.ai](https://blog.eleuther.ai/rotary-embeddings/) |
| Real Python — Async IO Walkthrough | Article | Day 1 | [realpython.com](https://realpython.com/async-io-python/) |
| Real Python — Decorators 101 | Article | Day 2 | [realpython.com](https://realpython.com/primer-on-python-decorators/) |
| Real Python — Generators 101 | Article | Day 3 | [realpython.com](https://realpython.com/introduction-to-python-generators/) |
| Real Python — Context Managers | Article | Day 3 | [realpython.com](https://realpython.com/python-with-statement/) |
| Pydantic V2 Docs | Docs | Day 1 | [docs.pydantic.dev](https://docs.pydantic.dev/latest/) |
| ArjanCodes — Ultimate Classes Guide | Video (20 min) | Day 2 | [youtube.com](https://www.youtube.com/watch?v=lX9UQp2NwTk) |
| LLaMA Paper (arXiv) | Paper | Day 4 | [arxiv.org](https://arxiv.org/abs/2302.13971) |
| RMSNorm Paper (arXiv) | Paper | Day 4 | [arxiv.org](https://arxiv.org/abs/1910.07467) |

---

## ✅ Week 1 Completion Criteria

You're ready for Week 2 when you can:

- [ ] Write async Python code with proper type hints from memory
- [ ] Implement decorators, generators, and context managers without reference
- [ ] Implement scaled dot-product attention from scratch
- [ ] Implement multi-head attention with causal masking from scratch
- [ ] Explain RoPE and implement it
- [ ] Explain RMSNorm vs LayerNorm and implement RMSNorm
- [ ] Explain SwiGLU and implement a gated FFN
- [ ] Build and train a minimal Transformer that generates text
- [ ] Score 4+ on all self-assessment items

---

## Career ROI Assessment

| Metric | Value |
|---|---|
| Career Impact | Very High |
| Estimated Time | 20 hours |
| Interview Frequency | Every AI/LLM interview |
| Salary Impact | Baseline (non-negotiable foundation) |
| Market Demand | Critical |
| Priority | 🔴 Critical |
| Confidence | High |

> [!TIP]
> **Don't rush.** If a topic takes longer than estimated, spend the extra time. A shaky foundation costs 10x more later when you're debugging RAG pipelines or fine-tuning models. Deep understanding > speed.

---

*CareerAI — Learning Intelligence*  
*Plan generated: 2026-07-02*  
*Week 1 of 12 — Operation Maximum Package*
