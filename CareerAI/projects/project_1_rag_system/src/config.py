"""
IntelliRAG — Configuration & Settings

Centralized environment configuration using pydantic-settings.
All secrets loaded from .env file; never hardcoded.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- Application ---
    app_name: str = "IntelliRAG"
    debug: bool = False

    # --- LLM Provider ---
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    llm_model: str = Field(default="gpt-4o", alias="LLM_MODEL")
    llm_temperature: float = 0.0
    llm_max_tokens: int = 1024

    # --- Embedding ---
    embedding_model: str = Field(
        default="text-embedding-3-small", alias="EMBEDDING_MODEL"
    )
    embedding_dimensions: int = 1536

    # --- Cohere (Re-ranking) ---
    cohere_api_key: str = Field(default="", alias="COHERE_API_KEY")
    rerank_model: str = "rerank-english-v3.0"
    rerank_top_n: int = 5

    # --- PostgreSQL + pgvector ---
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="intellirag", alias="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="postgres", alias="POSTGRES_PASSWORD")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # --- Chunking ---
    chunk_size: int = 1000
    chunk_overlap: int = 200
    child_chunk_size: int = 200

    # --- Retrieval ---
    retrieval_top_k: int = 25  # Initial retrieval count (before re-ranking)
    final_top_k: int = 5  # Final context chunks sent to LLM
    hybrid_alpha: float = 0.5  # Weight: 0=BM25 only, 1=semantic only

    # --- Evaluation ---
    langfuse_public_key: str = Field(default="", alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field(
        default="https://cloud.langfuse.com", alias="LANGFUSE_HOST"
    )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance. Call this throughout the app."""
    return Settings()
