"""Gemini LangChain provider configuration."""

from __future__ import annotations

import os

from langchain_core.language_models.chat_models import BaseChatModel


def get_provider() -> BaseChatModel:
    """Build the Gemini chat model from environment variables.

    Returns:
        A configured ``ChatGoogleGenerativeAI`` instance.
    """

    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        google_api_key=os.environ["GOOGLE_API_KEY"],
        model=os.environ.get("GEMINI_MODEL", "gemini-2.0-flash"),
        temperature=float(os.environ.get("LLM_TEMPERATURE", "0.2")),
        max_output_tokens=int(os.environ.get("LLM_MAX_TOKENS", "1500")),
    )
