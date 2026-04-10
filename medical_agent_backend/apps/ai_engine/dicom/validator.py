"""Validation helpers for DICOM files and metadata."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pydicom


class DicomValidator:
    """Validate DICOM files before processing."""

    required_tags = ("PatientID", "Modality")

    def validate_file(self, dicom_path: Path) -> pydicom.dataset.FileDataset:
        """Validate that a path points to a readable DICOM file.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            The loaded ``FileDataset`` for downstream processing.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file is not a readable DICOM or lacks pixel data.
        """

        if not dicom_path.exists():
            raise FileNotFoundError(f"DICOM file not found: {dicom_path}")

        dataset = pydicom.dcmread(dicom_path)
        if not hasattr(dataset, "pixel_array"):
            raise ValueError(f"DICOM file does not contain pixel data: {dicom_path}")
        return dataset

    def extract_metadata(self, dataset: pydicom.dataset.FileDataset) -> dict[str, Any]:
        """Extract metadata from a validated dataset.

        Args:
            dataset: Loaded DICOM dataset.

        Returns:
            A normalized metadata dictionary.
        """

        return {
            "patient_id": getattr(dataset, "PatientID", "Unknown"),
            "study_id": getattr(dataset, "StudyID", "Unknown"),
            "study_date": getattr(dataset, "StudyDate", "Unknown"),
            "modality": getattr(dataset, "Modality", "Unknown"),
            "series_description": getattr(dataset, "SeriesDescription", ""),
        }
