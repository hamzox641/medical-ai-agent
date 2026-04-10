"""Risk scoring utilities for the refactored vision pipeline."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


class RiskScorer:
    """Compute bounded risk scores from classification and segmentation outputs."""

    high_risk_pathologies = {
        "pneumonia",
        "infiltration",
        "consolidation",
        "pneumothorax",
        "pleural effusion",
        "mass",
        "nodule",
        "atelectasis",
        "edema",
    }
    moderate_risk_pathologies = {
        "cardiomegaly",
        "pleural thickening",
        "fibrosis",
        "emphysema",
    }

    def score(
        self,
        classification: dict[str, Any],
        segmentation: dict[str, Any],
    ) -> dict[str, Any]:
        """Compute the clinical risk score.

        Args:
            classification: Classification output.
            segmentation: Segmentation output.

        Returns:
            A normalized risk assessment dictionary.
        """

        risk_score = 0
        risk_factors: list[str] = []

        pathology = classification.get("top_pathology", "Unknown")
        pathology_lower = pathology.lower()
        confidence = float(classification.get("top_confidence", 0.0))
        nodules = int(segmentation.get("num_nodules", 0))
        affected_area = float(segmentation.get("nodule_percentage", 0.0))

        if any(item in pathology_lower for item in self.high_risk_pathologies):
            risk_score += 2
            risk_factors.append(f"High-risk pathology: {pathology}")
        elif any(item in pathology_lower for item in self.moderate_risk_pathologies):
            risk_score += 1
            risk_factors.append(f"Moderate-risk pathology: {pathology}")

        if confidence > 0.7:
            risk_score += 3
            risk_factors.append(f"High confidence: {confidence:.1%}")
        elif confidence > 0.5:
            risk_score += 2
            risk_factors.append(f"Moderate confidence: {confidence:.1%}")
        elif confidence > 0.3:
            risk_score += 1
            risk_factors.append(f"Low confidence: {confidence:.1%}")

        if nodules > 0:
            risk_score += 2
            risk_factors.append(f"{nodules} nodule(s) detected")

        if affected_area > 1.0:
            risk_score += 2
            risk_factors.append(f"Affected area: {affected_area:.1f}%")
        elif affected_area > 0.5:
            risk_score += 1
            risk_factors.append(f"Small affected area: {affected_area:.1f}%")

        risk_score = min(risk_score, 7)
        if risk_score >= 5:
            risk_level = "HIGH"
            urgency = "URGENT"
            interpretation = "HIGH RISK - urgent consultation recommended."
            color = "red"
        elif risk_score >= 3:
            risk_level = "MODERATE"
            urgency = "MODERATE"
            interpretation = "MODERATE RISK - follow-up required."
            color = "orange"
        else:
            risk_level = "LOW"
            urgency = "NON-URGENT"
            interpretation = "LOW RISK - standard surveillance."
            color = "green"

        logger.debug("Risk score computed: %s/7", risk_score)
        return {
            "risk_score": risk_score,
            "score": risk_score,
            "risk_level": risk_level,
            "level": risk_level,
            "urgency": urgency,
            "risk_factors": risk_factors,
            "factors": risk_factors,
            "interpretation": interpretation,
            "color": color,
        }
