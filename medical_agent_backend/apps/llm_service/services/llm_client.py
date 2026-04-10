"""Legacy compatibility wrapper around the new LangChain LLM client."""

from __future__ import annotations

from apps.llm_service.client import LLMClient as LangChainLLMClient


class LegacyModelAdapter:
    """Adapter exposing a legacy ``generate`` method over a chat model."""

    def __init__(self, model) -> None:
        """Initialize the adapter.

        Args:
            model: LangChain chat model instance.
        """

        self.model = model

    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **_: object,
    ) -> str:
        """Generate text using the wrapped chat model.

        Args:
            prompt: User prompt.
            system_prompt: Optional system instructions.
            max_tokens: Unused legacy argument.
            temperature: Unused legacy argument.

        Returns:
            Generated text content.
        """

        if system_prompt:
            messages = [("system", system_prompt), ("human", prompt)]
        else:
            messages = [("human", prompt)]
        response = self.model.invoke(messages)
        return getattr(response, "content", str(response))


class LLMClient:
    """Compatibility factory matching the legacy ``LLMClient.create`` API."""

    @staticmethod
    def create(provider: str | None = None, api_key: str | None = None) -> LegacyModelAdapter:
        """Create an adapter around the refactored LangChain client.

        Args:
            provider: Optional provider override.
            api_key: Unused compatibility argument.

        Returns:
            A ``LegacyModelAdapter`` instance.
        """

        del api_key
        model = LangChainLLMClient(provider=provider).get_model()
        return LegacyModelAdapter(model)
