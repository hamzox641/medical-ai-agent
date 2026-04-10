"""OpenAI LangChain provider configuration."""

from __future__ import annotations

import os

from langchain_core.language_models.chat_models import BaseChatModel


def get_provider() -> BaseChatModel:
    """Build the OpenAI chat model from environment variables.

    Returns:
        A configured ``ChatOpenAI`` instance.
    """

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=float(os.environ.get("LLM_TEMPERATURE", "0.2")),
        max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "1500")),
    )
