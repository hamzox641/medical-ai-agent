"""Legacy chatbot wrapper backed by the new LangChain chat chain."""

from __future__ import annotations

from typing import Any

from apps.llm_service.chains.chat_chain import ChatChain
from apps.llm_service.client import LLMClient


class ReportChatbot:
    """Compatibility wrapper for the refactored report chatbot chain."""

    def __init__(self, llm_provider: str = "openai") -> None:
        """Initialize the chatbot wrapper.

        Args:
            llm_provider: LLM provider name.
        """

        self.chain = ChatChain(LLMClient(provider=llm_provider).get_model())

    def chat(
        self,
        user_message: str,
        report_context: dict[str, Any],
        conversation_history: list[dict[str, str]] | None = None,
    ) -> str:
        """Answer a question grounded in a report context.

        Args:
            user_message: User question.
            report_context: Report payload.
            conversation_history: Optional previous turns.

        Returns:
            Assistant answer text.
        """

        response = self.chain.run(
            question=user_message,
            report_context=report_context,
            history=conversation_history or [],
        )
        return response.response.answer
