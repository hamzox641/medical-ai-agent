"""Prompt template builder for structured medical report generation."""

from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate


def build_report_prompt(format_instructions: str) -> ChatPromptTemplate:
    """Build the report-generation prompt template.

    Args:
        format_instructions: Parser formatting instructions.

    Returns:
        A configured ``ChatPromptTemplate`` for report generation.
    """

    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a radiology reporting assistant. Produce a clinically cautious, "
                "evidence-based structured output. Use only the provided context.\n"
                "{format_instructions}",
            ),
            (
                "human",
                "PATIENT INFO:\n{patient_info}\n\n"
                "VISION FEATURES:\n{vision_features}\n\n"
                "RAG CONTEXT:\n{rag_context}\n\n"
                "Generate a structured medical report.",
            ),
        ]
    ).partial(format_instructions=format_instructions)
