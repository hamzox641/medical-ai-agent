"""Vision pipeline exports for classification, segmentation, and features."""

from __future__ import annotations

from apps.ai_engine.vision.classifier import VisionClassifier
from apps.ai_engine.vision.feature_extractor import FeatureExtractor, VisionFeatures
from apps.ai_engine.vision.risk_scorer import RiskScorer
from apps.ai_engine.vision.segmentor import VisionSegmentor


class VisionPipeline:
    """Coordinate the refactored vision analysis components."""

    def __init__(self) -> None:
        """Initialize the vision pipeline components."""

        self.classifier = VisionClassifier()
        self.segmentor = VisionSegmentor()
        self.feature_extractor = FeatureExtractor(risk_scorer=RiskScorer())

    def analyze(self, dicom_data) -> VisionFeatures:
        """Run the end-to-end vision stage.

        Args:
            dicom_data: Normalized ``DicomData`` instance.

        Returns:
            Structured ``VisionFeatures`` payload.
        """

        return self.feature_extractor.extract(dicom_data.image)


__all__ = [
    "FeatureExtractor",
    "RiskScorer",
    "VisionClassifier",
    "VisionFeatures",
    "VisionPipeline",
    "VisionSegmentor",
]
