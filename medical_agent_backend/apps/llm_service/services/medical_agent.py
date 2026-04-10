"""Legacy medical agent wrapper backed by the refactored orchestrator."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from apps.llm_service.client import LLMClient


class MedicalAgent:
    """Compatibility wrapper preserving the historical ``analyze_dicom`` API."""

    def __init__(self, llm_provider: str = "openai") -> None:
        """Initialize the compatibility wrapper.

        Args:
            llm_provider: LLM provider name.
        """

        from apps.ai_engine.pipeline.orchestrator import MedicalAgent as RefactoredMedicalAgent
        from apps.ai_engine.vision import VisionPipeline
        from apps.rag_system.retriever import RAGRetriever

        self.agent = RefactoredMedicalAgent(
            llm_client=LLMClient(provider=llm_provider),
            rag_retriever=RAGRetriever(),
            vision_pipeline=VisionPipeline(),
        )

    def analyze_dicom(self, dicom_path: str) -> dict[str, Any]:
        """Run the full analysis pipeline and return the legacy payload.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            Legacy API-compatible dictionary.
        """

        result = self.agent.analyze(Path(dicom_path), patient_info={})
        structured_report = getattr(result, "structured_report")
        vision_analysis = getattr(result, "vision_analysis")
        rag_documents = getattr(result, "rag_documents", [])
        return {
            "vision_analysis": {
                **vision_analysis,
                "metadata": getattr(result, "dicom_metadata", {}),
                "visualization_path": result.visualization_path,
            },
            "rag_context": {
                "num_docs": len(rag_documents),
                "documents": {"results": getattr(result, "rag_context", {}).get("documents", [])},
                "query": getattr(result, "rag_context", {}).get("query", ""),
                "results": getattr(result, "rag_context", {}).get("documents", []),
            },
            "medical_report": structured_report.to_text(),
            "recommendations": [item.model_dump() for item in structured_report.recommendations],
            "urgency": structured_report.urgency_level.upper(),
            "timestamp": datetime.now().isoformat(),
        }
