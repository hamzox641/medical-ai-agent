"""LangChain LCEL pipeline for validated report chatbot responses."""

from __future__ import annotations

import json
from typing import Any

from langchain.output_parsers.fix import OutputFixingParser
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from langchain_core.runnables import Runnable, RunnableLambda

from apps.llm_service.prompts.chat_prompt import build_chat_prompt
from apps.llm_service.schemas.chat import ChatResponse


class ChatChain:
    """Generate validated chat answers grounded in a report context."""

    def __init__(self, llm: BaseChatModel) -> None:
        """Initialize the chat chain.

        Args:
            llm: Configured LangChain chat model.
        """

        self.llm = llm
        self.parser = PydanticOutputParser(pydantic_object=ChatResponse)
        self.fix_parser = OutputFixingParser.from_llm(parser=self.parser, llm=self.llm)
        self.prompt = build_chat_prompt(self.parser.get_format_instructions())
        self.chain = self._build_chain()

    def _build_chain(self) -> Runnable[Any, ChatResponse]:
        """Build the LCEL chain with parser fallback.

        Returns:
            A runnable returning ``ChatResponse``.
        """

        text_chain = self.prompt | self.llm | StrOutputParser()
        primary = text_chain | RunnableLambda(self.parser.parse)
        fallback = text_chain | RunnableLambda(self.fix_parser.parse)
        return primary.with_fallbacks([fallback])

    def run(
        self,
        question: str,
        report_context: dict[str, Any],
        history: list[dict[str, str]] | None = None,
    ) -> ChatResponse:
        """Run the chat chain.

        Args:
            question: User question.
            report_context: Full report context for grounding.
            history: Previous turns represented as role/content dictionaries.

        Returns:
            A validated ``ChatResponse`` instance.
        """

        return self.chain.invoke(
            {
                "question": question,
                "report_context": json.dumps(report_context, indent=2, default=str),
                "history": self._to_messages(history or []),
            }
        )

    def _to_messages(self, history: list[dict[str, str]]) -> list[BaseMessage]:
        """Convert serialized history into LangChain messages.

        Args:
            history: Role/content dictionaries.

        Returns:
            A list of LangChain ``BaseMessage`` objects.
        """

        messages: list[BaseMessage] = []
        for item in history:
            role = item.get("role", "user")
            content = item.get("content", "")
            if role == "assistant":
                messages.append(AIMessage(content=content))
            else:
                messages.append(HumanMessage(content=content))
        return messages
