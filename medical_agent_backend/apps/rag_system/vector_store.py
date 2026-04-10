"""LangChain Chroma vector store initialization and persistence."""

from __future__ import annotations

import os
from pathlib import Path

from django.conf import settings
from langchain_chroma import Chroma
from langchain_core.vectorstores import VectorStoreRetriever


class MedicalVectorStore:
    """Manage the persisted Chroma vector store for medical guidelines."""

    def __init__(self) -> None:
        """Initialize the Chroma vector store."""

        self.persist_directory = Path(
            getattr(
                settings,
                "RAG_EMBEDDINGS_DIR",
                os.environ.get(
                    "RAG_EMBEDDINGS_DIR",
                    os.fspath(Path(settings.BASE_DIR) / "apps" / "rag_system" / "data" / "embeddings"),
                ),
            )
        )
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = os.environ.get("RAG_COLLECTION_NAME", "medical_guidelines")
        self.vector_store = Chroma(
            collection_name=self.collection_name,
            persist_directory=os.fspath(self.persist_directory),
            embedding_function=self._build_embeddings(),
        )

    def _build_embeddings(self):
        """Build the embedding backend for the vector store.

        Returns:
            A LangChain embeddings implementation.
        """

        from langchain_huggingface import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(
            model_name=os.environ.get(
                "RAG_EMBEDDING_MODEL",
                "sentence-transformers/all-MiniLM-L6-v2",
            )
        )

    def as_retriever(self, search_k: int | None = None) -> VectorStoreRetriever:
        """Expose the vector store as a LangChain retriever.

        Args:
            search_k: Optional override for the number of retrieved results.

        Returns:
            A configured LangChain retriever.
        """

        k = search_k or int(os.environ.get("RAG_TOP_K", "3"))
        return self.vector_store.as_retriever(search_kwargs={"k": k})
