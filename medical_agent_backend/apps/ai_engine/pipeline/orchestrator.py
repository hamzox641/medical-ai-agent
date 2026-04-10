"""Clean medical analysis orchestrator for DICOM, vision, RAG, and LLM."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import logging

from django.conf import settings
from langchain_core.documents import Document

from apps.ai_engine.dicom.processor import DicomProcessor
from apps.ai_engine.pipeline.visualizer import AnalysisVisualizer
from apps.ai_engine.vision import VisionPipeline
from apps.core.models import AnalysisResult
from apps.llm_service.chains.report_chain import ReportChain
from apps.llm_service.client import LLMClient
from apps.rag_system.retriever import RAGRetriever

logger = logging.getLogger(__name__)


class MedicalAgent:
    """Coordinate the complete AI pipeline with explicit dependencies."""

    def __init__(
        self,
        llm_client: LLMClient,
        rag_retriever: RAGRetriever,
        vision_pipeline: VisionPipeline,
        dicom_processor: DicomProcessor | None = None,
        visualizer: AnalysisVisualizer | None = None,
    ) -> None:
        """Initialize the orchestrator.

        Args:
            llm_client: Configured LLM client.
            rag_retriever: Semantic retriever dependency.
            vision_pipeline: Vision pipeline dependency.
            dicom_processor: Optional DICOM processor override.
            visualizer: Optional visualization generator override.
        """

        self.llm_client = llm_client
        self.rag_retriever = rag_retriever
        self.vision_pipeline = vision_pipeline
        self.dicom_processor = dicom_processor or DicomProcessor()
        self.visualizer = visualizer or AnalysisVisualizer()
        self.report_chain = ReportChain(self.llm_client.get_model())

    def analyze(self, dicom_path: Path, patient_info: dict[str, Any]) -> AnalysisResult:
        """Run the sequential analysis pipeline.

        Args:
            dicom_path: Path to the DICOM file.
            patient_info: Clinical context provided by the caller.

        Returns:
            An unsaved ``AnalysisResult`` instance populated with analysis data.
        """

        logger.info("Step 1/6 - loading DICOM")
        dicom_data = self.dicom_processor.load(dicom_path)

        logger.info("Step 2/6 - running vision pipeline")
        vision_features = self.vision_pipeline.analyze(dicom_data)

        logger.info("Step 3/6 - retrieving RAG documents")
        query = (
            f"Guidelines for {vision_features.classification.get('top_pathology', 'unknown')} "
            f"with urgency {vision_features.risk['urgency']}"
        )
        rag_docs = self.rag_retriever.retrieve(query)

        logger.info("Step 4/6 - generating structured report")
        structured_report = self.report_chain.run(
            vision_features=vision_features.to_serializable(),
            rag_context=[self._document_to_dict(doc) for doc in rag_docs],
            patient_info=patient_info,
        )

        logger.info("Step 5/6 - generating visualization")
        visualization_path = self.visualizer.generate(dicom_data, vision_features)

        logger.info("Step 6/6 - building analysis result model")
        result = AnalysisResult(
            top_pathology=vision_features.classification.get("top_pathology", ""),
            top_confidence=float(vision_features.classification.get("top_confidence", 0.0)),
            classification_data=vision_features.classification,
            num_nodules=int(vision_features.segmentation.get("num_nodules", 0)),
            nodule_percentage=float(vision_features.segmentation.get("nodule_percentage", 0.0)),
            segmentation_data=vision_features.segmentation,
            risk_score=int(vision_features.risk["risk_score"]),
            risk_factors=vision_features.risk["risk_factors"],
            interpretation=vision_features.risk["interpretation"],
            urgency=vision_features.risk["urgency"],
            medical_report=structured_report.to_text(),
            recommendations=[item.model_dump() for item in structured_report.recommendations],
            rag_context={"documents": [self._document_to_dict(doc) for doc in rag_docs], "query": query},
            visualization_path=os.fspath(visualization_path.relative_to(Path(settings.MEDIA_ROOT))),
        )
        result.structured_report = structured_report
        result.vision_analysis = vision_features.to_serializable()
        result.rag_documents = rag_docs
        result.dicom_metadata = dicom_data.metadata
        return result

    def _document_to_dict(self, document: Document) -> dict[str, Any]:
        """Convert a LangChain document into a serializable dictionary.

        Args:
            document: LangChain document.

        Returns:
            Serializable document payload.
        """

        return {
            "content": document.page_content,
            "metadata": dict(document.metadata),
            "source": document.metadata.get("source", ""),
        }
