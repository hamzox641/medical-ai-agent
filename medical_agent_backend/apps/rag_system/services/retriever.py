"""Legacy compatibility wrapper for the refactored LangChain retriever."""

from __future__ import annotations

from apps.rag_system.retriever import RAGRetriever


class DocumentRetriever:
    """Compatibility wrapper preserving the historical retrieval payload."""

    def __init__(self) -> None:
        """Initialize the compatibility wrapper."""

        self.retriever = RAGRetriever()

    def retrieve(self, query: str, n_results: int = 5, **_: object):
        """Retrieve documents and return the legacy dictionary structure.

        Args:
            query: Semantic query string.
            n_results: Unused compatibility argument.

        Returns:
            Legacy retrieval dictionary.
        """

        del n_results
        documents = self.retriever.retrieve(query)
        results = [
            {
                "content": document.page_content,
                "text": document.page_content,
                "source": document.metadata.get("source", ""),
                "filename": document.metadata.get("source", ""),
                "disease": document.metadata.get("disease", ""),
                "similarity": document.metadata.get("score", 0.0),
                "score": document.metadata.get("score", 0.0),
                "metadata": dict(document.metadata),
                "id": document.metadata.get("id"),
            }
            for document in documents
        ]
        return {"query": query, "num_docs": len(results), "results": results}
