"""Legacy compatibility wrapper around the refactored vision pipeline."""

from __future__ import annotations

from pathlib import Path

from apps.ai_engine.dicom.processor import DicomProcessor


class HybridVisionSystem:
    """Compatibility class preserving the historical ``analyze`` API."""

    def __init__(self) -> None:
        """Initialize the compatibility wrapper."""

        from apps.ai_engine.pipeline.visualizer import AnalysisVisualizer
        from apps.ai_engine.vision import VisionPipeline
        from django.conf import settings

        self.dicom_processor = DicomProcessor()
        self.vision_pipeline = VisionPipeline()
        self.visualizer = AnalysisVisualizer()
        self.settings = settings

    def analyze_dicom(self, dicom_path: str):
        """Analyze a DICOM file.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            Legacy analysis payload.
        """

        return self.analyze(dicom_path)

    def analyze(self, dicom_path: str):
        """Run the legacy-compatible vision analysis flow.

        Args:
            dicom_path: Path to the DICOM file.

        Returns:
            Legacy dictionary payload used by existing views.
        """

        dicom_data = self.dicom_processor.load(Path(dicom_path))
        vision_features = self.vision_pipeline.analyze(dicom_data)
        visualization_path = self.visualizer.generate(dicom_data, vision_features)
        payload = vision_features.to_serializable()
        payload["metadata"] = dicom_data.metadata
        payload["visualization_path"] = str(
            visualization_path.relative_to(Path(self.settings.MEDIA_ROOT))
        )
        return payload
