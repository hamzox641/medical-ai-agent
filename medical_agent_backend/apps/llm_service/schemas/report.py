"""Structured Pydantic schemas for medical report generation."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Finding(BaseModel):
    """Represents a structured imaging finding.

    Attributes:
        description: Human-readable description of the finding.
        severity: Clinical severity label.
        location: Anatomical location of the finding.
        confidence: Model confidence for the finding.
    """

    description: str
    severity: Literal["low", "moderate", "high", "critical"]
    location: str
    confidence: float = Field(ge=0.0, le=1.0)


class Recommendation(BaseModel):
    """Represents a structured clinical recommendation.

    Attributes:
        action: Recommended next action.
        urgency: Priority associated with the action.
        rationale: Brief explanation supporting the recommendation.
    """

    action: str
    urgency: Literal["routine", "urgent", "immediate"]
    rationale: str


class MedicalReportOutput(BaseModel):
    """Validated LLM output for the medical report chain.

    Attributes:
        patient_summary: Summary of the clinical context.
        main_pathology: Primary pathology highlighted by the report.
        confidence_score: Confidence in the main pathology.
        findings: Structured list of findings.
        recommendations: Structured list of recommendations.
        urgency_level: Overall urgency assessment.
        clinical_notes: Concise narrative notes for clinicians.
        limitations: Explicit limitations of the automated analysis.
    """

    patient_summary: str
    main_pathology: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    findings: list[Finding]
    recommendations: list[Recommendation]
    urgency_level: Literal["low", "moderate", "high", "critical"]
    clinical_notes: str
    limitations: str

    def to_text(self) -> str:
        """Render the structured report as plain text.

        Returns:
            A compact plain-text representation suitable for legacy API
            consumers.
        """

        findings_text = "\n".join(
            f"- {finding.description} ({finding.severity}, {finding.location}, confidence {finding.confidence:.0%})"
            for finding in self.findings
        )
        recommendations_text = "\n".join(
            f"- {recommendation.action} [{recommendation.urgency}] - {recommendation.rationale}"
            for recommendation in self.recommendations
        )
        return (
            "PATIENT SUMMARY\n"
            f"{self.patient_summary}\n\n"
            "MAIN PATHOLOGY\n"
            f"{self.main_pathology} ({self.confidence_score:.0%})\n\n"
            "FINDINGS\n"
            f"{findings_text or '- No specific findings reported'}\n\n"
            "RECOMMENDATIONS\n"
            f"{recommendations_text or '- Clinical correlation recommended'}\n\n"
            "CLINICAL NOTES\n"
            f"{self.clinical_notes}\n\n"
            "LIMITATIONS\n"
            f"{self.limitations}"
        )
