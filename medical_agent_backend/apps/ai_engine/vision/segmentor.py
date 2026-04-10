"""MONAI-based lung segmentation wrapper."""

from __future__ import annotations

from typing import Any

import logging

import numpy as np

from apps.ai_engine.models.monai_segmenter import LungSegmenter

logger = logging.getLogger(__name__)


class VisionSegmentor:
    """Thin wrapper around the legacy MONAI segmenter."""

    def __init__(self) -> None:
        """Initialize the segmentor."""

        self._segmentor = LungSegmenter()

    def segment(self, image: np.ndarray) -> dict[str, Any]:
        """Segment anomalies from a normalized X-ray.

        Args:
            image: Normalized image data.

        Returns:
            Segmentation payload with mask-derived statistics.
        """

        logger.debug("Running vision segmentor")
        return self._segmentor.segment(image)
