"""
IntelliRAG — FastAPI Application

Production API server exposing the RAG pipeline endpoints:
- POST /query — Ask a question, get a grounded answer with citations
- POST /ingest — Upload and ingest new documents
- GET /health — Health check
- GET /stats — Retrieval and evaluation statistics
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional
import tempfile
import os

from src.config import get_settings
from src.ingestion.loader import load_pdf, load_markdown
from src.ingestion.chunker import recursive_chunk
from src.retrieval.vector_store import add_documents, semantic_search
from src.retrieval.hybrid_search import hybrid_search, get_bm25_store
from src.retrieval.reranker import rerank
from src.generation.llm_client import generate_response
from src.generation.guardrails import check_hallucination
from src.generation.prompts import format_context


# --- App Setup ---
app = FastAPI(
    title="IntelliRAG",
    description="Production-Grade RAG System with Evaluation Pipeline",
    version="1.0.0",
)


# --- Request / Response Models ---
class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = None
    use_reranking: bool = True
    use_guardrails: bool = True


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]
    is_grounded: bool
    confidence_score: float
    flagged_claims: list[str]


class IngestResponse(BaseModel):
    message: str
    chunks_created: int
    document_ids: list[str]


# --- Endpoints ---
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "IntelliRAG"}


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Ask a question and get a grounded answer with citations.

    The pipeline:
    1. Hybrid search (BM25 + semantic) to retrieve candidates
    2. Cross-encoder re-ranking to refine results
    3. LLM generation with citation enforcement
    4. Guardrail check for hallucination detection
    """
    settings = get_settings()
    top_k = request.top_k or settings.final_top_k

    # Step 1: Hybrid retrieval
    candidates = hybrid_search(request.question, top_k=settings.retrieval_top_k)

    if not candidates:
        return QueryResponse(
            answer="No relevant documents found. Please ingest documents first.",
            sources=[],
            is_grounded=True,
            confidence_score=1.0,
            flagged_claims=[],
        )

    # Step 2: Re-rank
    if request.use_reranking:
        top_docs = rerank(request.question, candidates, top_n=top_k)
    else:
        top_docs = candidates[:top_k]

    # Step 3: Generate response
    answer = generate_response(request.question, top_docs)

    # Step 4: Guardrail check
    is_grounded = True
    confidence = 1.0
    flagged = []

    if request.use_guardrails:
        context_str = format_context(top_docs)
        guardrail_result = check_hallucination(answer, context_str)
        is_grounded = guardrail_result.is_grounded
        confidence = guardrail_result.confidence_score
        flagged = guardrail_result.flagged_claims

    # Build source list for response
    sources = []
    for doc in top_docs:
        sources.append({
            "source": doc.metadata.get("source_file", doc.metadata.get("source_url", "unknown")),
            "chunk_index": doc.metadata.get("chunk_index"),
            "rerank_score": doc.metadata.get("rerank_score"),
        })

    return QueryResponse(
        answer=answer,
        sources=sources,
        is_grounded=is_grounded,
        confidence_score=confidence,
        flagged_claims=flagged,
    )


@app.post("/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """Upload and ingest a document into the RAG system.

    Supports PDF and Markdown files. The document is:
    1. Parsed into text
    2. Split into chunks
    3. Embedded and stored in pgvector
    4. Indexed in BM25 for hybrid search
    """
    # Validate file type
    filename = file.filename or "upload"
    ext = os.path.splitext(filename)[1].lower()

    if ext not in (".pdf", ".md"):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: .pdf, .md",
        )

    # Save to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Load document
        if ext == ".pdf":
            documents = load_pdf(tmp_path)
        else:
            documents = load_markdown(tmp_path)

        # Chunk
        chunks = recursive_chunk(documents)

        # Store in vector DB
        doc_ids = add_documents(chunks)

        # Index in BM25
        bm25_store = get_bm25_store()
        bm25_store.add_documents(chunks)

        return IngestResponse(
            message=f"Successfully ingested '{filename}'",
            chunks_created=len(chunks),
            document_ids=doc_ids,
        )
    finally:
        os.unlink(tmp_path)
