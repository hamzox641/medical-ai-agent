"""Guideline ingestion pipeline for rebuilding the Chroma index."""

from __future__ import annotations

import os
from pathlib import Path

from django.conf import settings

from apps.rag_system.vector_store import MedicalVectorStore


class GuidelineIngestion:
    """Load and index medical guideline documents into Chroma."""

    def __init__(self, vector_store: MedicalVectorStore | None = None) -> None:
        """Initialize the ingestion pipeline.

        Args:
            vector_store: Optional vector store dependency.
        """

        self.vector_store = vector_store or MedicalVectorStore()
        self.guidelines_dir = Path(
            getattr(
                settings,
                "RAG_DATA_DIR",
                os.environ.get(
                    "RAG_DATA_DIR",
                    os.fspath(Path(settings.BASE_DIR) / "apps" / "rag_system" / "data" / "medical_guidelines"),
                ),
            )
        )

    def load_documents(self):
        """Load and split guideline files using LangChain loaders.

        Returns:
            A list of chunked LangChain documents.
        """

        from langchain_community.document_loaders import PyPDFLoader, TextLoader
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=int(os.environ.get("RAG_CHUNK_SIZE", "1000")),
            chunk_overlap=int(os.environ.get("RAG_CHUNK_OVERLAP", "200")),
        )
        documents = []
        for path in sorted(self.guidelines_dir.iterdir()):
            if path.suffix.lower() == ".txt":
                loader = TextLoader(os.fspath(path), encoding="utf-8")
            elif path.suffix.lower() == ".pdf":
                loader = PyPDFLoader(os.fspath(path))
            else:
                continue
            documents.extend(loader.load())
        return splitter.split_documents(documents)

    def rebuild(self) -> int:
        """Rebuild the persisted Chroma index from source guidelines.

        Returns:
            Number of indexed document chunks.
        """

        documents = self.load_documents()
        if documents:
            self.vector_store.vector_store.delete_collection()
            self.vector_store = MedicalVectorStore()
            self.vector_store.vector_store.add_documents(documents)
        return len(documents)
