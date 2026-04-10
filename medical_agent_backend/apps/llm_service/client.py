"""Single LangChain client entry point for configured chat models."""

from __future__ import annotations

import os
from importlib import import_module

from langchain_core.language_models.chat_models import BaseChatModel


class LLMClient:
    """Factory for LangChain chat models.

    The provider is selected through the ``LLM_PROVIDER`` environment
    variable and lazy imports are used to avoid importing unused SDKs.
    """

    def __init__(self, provider: str | None = None) -> None:
        """Initialize the LLM client configuration.

        Args:
            provider: Optional provider override. If omitted, the value is
                taken from ``LLM_PROVIDER``.
        """

        self.provider = (provider or os.environ.get("LLM_PROVIDER", "openai")).lower()

    def get_model(self) -> BaseChatModel:
        """Return the configured LangChain chat model.

        Returns:
            A configured LangChain ``BaseChatModel`` instance.

        Raises:
            ValueError: If the provider is unsupported.
        """

        provider_modules = {
            "anthropic": "apps.llm_service.providers.anthropic",
            "openai": "apps.llm_service.providers.openai",
            "gemini": "apps.llm_service.providers.gemini",
        }
        module_path = provider_modules.get(self.provider)
        if module_path is None:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

        module = import_module(module_path)
        return module.get_provider()
