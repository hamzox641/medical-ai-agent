"""Feature fusion and dimensionality reduction for the vision pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import logging

import numpy as np

from apps.ai_engine.models.quantum_optimizer import QuantumOptimizer
from apps.ai_engine.services.features_extractor import FeaturesExtractor as LegacyFeaturesExtractor
from apps.ai_engine.vision.risk_scorer import RiskScorer

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class VisionFeatures:
    """Structured output of the vision analysis stage.

    Attributes:
        classification: Classification output.
        segmentation: Segmentation output.
        fused_features_1536: Combined visual feature vector.
        optimized_features_768: Reduced feature vector.
        feature_stats: Statistics gathered during extraction.
        optimization_stats: Statistics gathered during reduction.
        risk: Risk assessment payload.
    """

    classification: dict[str, Any]
    segmentation: dict[str, Any]
    fused_features_1536: list[float]
    optimized_features_768: list[float]
    feature_stats: dict[str, Any]
    optimization_stats: dict[str, Any]
    risk: dict[str, Any]

    def to_serializable(self) -> dict[str, Any]:
        """Convert the dataclass into a JSON-friendly dictionary.

        Returns:
            Serializable vision analysis payload.
        """

        return {
            "classification": self.classification,
            "segmentation": self.segmentation,
            "risk_score": self.risk["risk_score"],
            "risk_level": self.risk["risk_level"],
            "urgency": self.risk["urgency"],
            "risk_factors": self.risk["risk_factors"],
            "interpretation": self.risk["interpretation"],
            "color": self.risk["color"],
            "fused_features_1536": self.fused_features_1536,
            "optimized_features_768": self.optimized_features_768,
            "feature_stats": self.feature_stats,
            "optimization_stats": self.optimization_stats,
        }


class FeatureExtractor:
    """Fuse classifier/segmentor features and reduce them to 768 dimensions."""

    def __init__(self, risk_scorer: RiskScorer | None = None) -> None:
        """Initialize the feature extractor.

        Args:
            risk_scorer: Optional risk scorer dependency.
        """

        self._legacy_extractor = LegacyFeaturesExtractor()
        self._optimizer = QuantumOptimizer(input_dim=1536, output_dim=768, mode="classical")
        self._risk_scorer = risk_scorer or RiskScorer()

    def extract(self, image: np.ndarray) -> VisionFeatures:
        """Extract fused and reduced visual features.

        Args:
            image: Normalized DICOM image array.

        Returns:
            Structured ``VisionFeatures`` payload.
        """

        logger.info("Extracting fused vision features")
        extraction = self._legacy_extractor.extract_all(image)
        optimization = self._optimizer.optimize(extraction["fused_1536"])
        risk = self._risk_scorer.score(extraction["classification"], extraction["segmentation"])
        return VisionFeatures(
            classification=extraction["classification"],
            segmentation=extraction["segmentation"],
            fused_features_1536=np.asarray(extraction["fused_1536"]).tolist(),
            optimized_features_768=np.asarray(optimization["optimized_768"]).tolist(),
            feature_stats=extraction["feature_stats"],
            optimization_stats={
                "reduction_rate": optimization["reduction_rate"],
                "variance_retained": optimization["variance_retained"],
                "input_norm": optimization["input_norm"],
                "output_norm": optimization["output_norm"],
                "method": optimization["method"],
            },
            risk=risk,
        )
