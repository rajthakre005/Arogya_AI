"""
===========================================
 AROGYA AI — Centralized Configuration
===========================================
All environment variables and settings in one place.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application-wide settings loaded from environment."""

    # ── API Keys ──
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # ── LLM Configuration ──
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 1024

    # ── Embedding Configuration ──
    EMBEDDING_MODEL: str = "gemini-embedding-001"

    # ── RAG Configuration ──
    RAG_CHUNK_SIZE: int = 512
    RAG_CHUNK_OVERLAP: int = 128
    RAG_RETRIEVER_K: int = 5


settings = Settings()
