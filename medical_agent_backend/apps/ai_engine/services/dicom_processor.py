"""Legacy compatibility wrapper for the refactored DICOM processor."""

from __future__ import annotations

from pathlib import Path

from apps.ai_engine.dicom.processor import DicomProcessor


class DicomProcessorService:
    """Compatibility service preserving the historical return signature."""

    def __init__(self) -> None:
        """Initialize the compatibility wrapper."""

        self.processor = DicomProcessor()

    def load_and_preprocess(self, dicom_path: str):
        """Load a DICOM file and return the legacy tuple response.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            A tuple ``(image, metadata)``.
        """

        dicom_data = self.processor.load(Path(dicom_path))
        return dicom_data.image, dicom_data.metadata
