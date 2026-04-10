"""PNG visualizer for annotated chest X-ray outputs."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from django.conf import settings

if TYPE_CHECKING:
    from apps.ai_engine.dicom.processor import DicomData
    from apps.ai_engine.vision.feature_extractor import VisionFeatures

logger = logging.getLogger(__name__)


class AnalysisVisualizer:
    """Generate annotated PNG visualizations for analysis results."""

    def generate(self, dicom_data: "DicomData", vision_features: "VisionFeatures") -> Path:
        """Generate a PNG summary for a DICOM analysis.

        Args:
            dicom_data: Loaded DICOM data.
            vision_features: Vision pipeline output.

        Returns:
            Path to the generated visualization.
        """

        output_dir = Path(settings.MEDIA_ROOT) / "visualizations"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{dicom_data.path.stem}_analysis.png"

        logger.info("Generating visualization: %s", output_path)
        figure, axis = plt.subplots(figsize=(8, 8))
        axis.imshow(dicom_data.image, cmap="gray")
        axis.set_title(
            f"{vision_features.classification.get('top_pathology', 'Unknown')} | "
            f"risk {vision_features.risk['risk_score']}/7"
        )
        axis.axis("off")
        figure.tight_layout()
        figure.savefig(output_path, dpi=150)
        plt.close(figure)
        return output_path
