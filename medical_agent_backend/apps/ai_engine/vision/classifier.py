"""TorchXRayVision-based chest X-ray classification wrapper."""

from __future__ import annotations

from typing import Any

import logging

import numpy as np

from apps.ai_engine.models.xrv_classifier import XRayClassifier

logger = logging.getLogger(__name__)


class VisionClassifier:
    """Thin wrapper around the legacy TorchXRayVision classifier."""

    def __init__(self) -> None:
        """Initialize the classifier."""

        self._classifier = XRayClassifier()

    def classify(self, image: np.ndarray) -> dict[str, Any]:
        """Classify pathologies from a normalized X-ray.

        Args:
            image: Normalized image data.

        Returns:
            Classification payload containing top pathology and confidences.
        """

        logger.debug("Running vision classifier")
        return self._classifier.classify(image)
