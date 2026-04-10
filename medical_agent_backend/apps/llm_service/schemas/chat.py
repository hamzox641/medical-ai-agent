"""Structured Pydantic schemas for report chat responses."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ChatTurn(BaseModel):
    """Represents one validated assistant answer in the chat flow.

    Attributes:
        question: The user question that triggered the response.
        answer: The assistant answer.
        sources: Source identifiers used to answer.
        confidence: Confidence score for the answer.
    """

    question: str
    answer: str
    sources: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, default=1.0)


class ChatResponse(BaseModel):
    """Represents the validated output of the chat chain.

    Attributes:
        response: Primary answer payload.
        follow_up_suggestions: Suggested follow-up questions.
    """

    response: ChatTurn
    follow_up_suggestions: list[str] = Field(default_factory=list)
