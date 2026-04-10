"""Anthropic LangChain provider configuration."""

from __future__ import annotations

import os

from langchain_core.language_models.chat_models import BaseChatModel


def get_provider() -> BaseChatModel:
    """Build the Anthropic chat model from environment variables.

    Returns:
        A configured ``ChatAnthropic`` instance.
    """

    from langchain_anthropic import ChatAnthropic

    return ChatAnthropic(
        anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
        model=os.environ.get("ANTHROPIC_MODEL", "claude-3-5-sonnet-20240620"),
        temperature=float(os.environ.get("LLM_TEMPERATURE", "0.2")),
        max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "1500")),
    )
