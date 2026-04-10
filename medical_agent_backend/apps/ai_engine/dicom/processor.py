"""DICOM loading and normalization utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import logging

import numpy as np

from apps.ai_engine.dicom.validator import DicomValidator

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class DicomData:
    """Container for normalized DICOM image data and metadata.

    Attributes:
        path: Original DICOM file path.
        image: Normalized image array in the ``[0, 1]`` range.
        metadata: Extracted DICOM metadata.
        original_shape: Original image shape before any downstream resize.
    """

    path: Path
    image: np.ndarray
    metadata: dict[str, Any]
    original_shape: tuple[int, ...]


class DicomProcessor:
    """Load and normalize DICOM images for the AI pipeline."""

    def __init__(self, validator: DicomValidator | None = None) -> None:
        """Initialize the processor.

        Args:
            validator: Optional DICOM validator instance.
        """

        self.validator = validator or DicomValidator()

    def load(self, dicom_path: Path) -> DicomData:
        """Load and normalize a DICOM file.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            A normalized ``DicomData`` payload.
        """

        logger.info("Loading DICOM file: %s", dicom_path)
        dataset = self.validator.validate_file(dicom_path)
        image = dataset.pixel_array.astype(np.float32)
        normalized = (image - image.min()) / (image.max() - image.min() + 1e-8)
        metadata = self.validator.extract_metadata(dataset)
        metadata["shape"] = tuple(normalized.shape)
        return DicomData(
            path=dicom_path,
            image=normalized,
            metadata=metadata,
            original_shape=tuple(image.shape),
        )
