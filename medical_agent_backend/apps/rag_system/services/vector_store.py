"""Legacy compatibility wrapper for the refactored Chroma vector store."""

from __future__ import annotations

from apps.rag_system.vector_store import MedicalVectorStore


class VectorStore(MedicalVectorStore):
    """Backward-compatible alias for the refactored vector store."""

    pass
