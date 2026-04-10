"""LangChain semantic retriever for medical guideline documents."""

from __future__ import annotations

from langchain_core.documents import Document

from apps.rag_system.vector_store import MedicalVectorStore


class RAGRetriever:
    """Retrieve semantically relevant medical guideline documents."""

    def __init__(self, vector_store: MedicalVectorStore | None = None) -> None:
        """Initialize the retriever.

        Args:
            vector_store: Optional vector store dependency.
        """

        self.vector_store = vector_store or MedicalVectorStore()
        self.retriever = self.vector_store.as_retriever()

    def retrieve(self, query: str) -> list[Document]:
        """Retrieve relevant documents for a query.

        Args:
            query: Semantic search query.

        Returns:
            A list of LangChain ``Document`` objects.
        """

        return self.retriever.invoke(query)
