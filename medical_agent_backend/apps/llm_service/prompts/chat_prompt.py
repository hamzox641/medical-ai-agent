"""Prompt template builder for structured report chat answers."""

from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def build_chat_prompt(format_instructions: str) -> ChatPromptTemplate:
    """Build the chatbot prompt template.

    Args:
        format_instructions: Parser formatting instructions.

    Returns:
        A configured ``ChatPromptTemplate`` for the report chatbot.
    """

    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You answer questions about a radiology report. Stay grounded in the report "
                "context and retrieved sources. Be concise and safe.\n"
                "REPORT CONTEXT:\n{report_context}\n\n"
                "{format_instructions}",
            ),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    ).partial(format_instructions=format_instructions)
