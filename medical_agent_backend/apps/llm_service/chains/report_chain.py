"""LangChain LCEL pipeline for validated medical report generation."""

from __future__ import annotations

import json
from typing import Any

from langchain.output_parsers.fix import OutputFixingParser
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from langchain_core.runnables import Runnable, RunnableLambda

from apps.llm_service.prompts.report_prompt import build_report_prompt
from apps.llm_service.schemas.report import MedicalReportOutput


class ReportChain:
    """Generate validated medical reports from vision and RAG context."""

    def __init__(self, llm: BaseChatModel) -> None:
        """Initialize the report chain.

        Args:
            llm: Configured LangChain chat model.
        """

        self.llm = llm
        self.parser = PydanticOutputParser(pydantic_object=MedicalReportOutput)
        self.fix_parser = OutputFixingParser.from_llm(parser=self.parser, llm=self.llm)
        self.prompt = build_report_prompt(self.parser.get_format_instructions())
        self.chain = self._build_chain()

    def _build_chain(self) -> Runnable[Any, MedicalReportOutput]:
        """Build the LCEL chain with parser fallback.

        Returns:
            A runnable returning ``MedicalReportOutput``.
        """

        text_chain = self.prompt | self.llm | StrOutputParser()
        primary = text_chain | RunnableLambda(self.parser.parse)
        fallback = text_chain | RunnableLambda(self.fix_parser.parse)
        return primary.with_fallbacks([fallback])

    def run(
        self,
        vision_features: dict[str, Any],
        rag_context: list[dict[str, Any]],
        patient_info: dict[str, Any],
    ) -> MedicalReportOutput:
        """Run the report chain.

        Args:
            vision_features: Structured output from the vision pipeline.
            rag_context: Retrieved guideline documents.
            patient_info: Patient context provided by the caller.

        Returns:
            A validated ``MedicalReportOutput`` instance.
        """

        return self.chain.invoke(
            {
                "vision_features": json.dumps(vision_features, indent=2, default=str),
                "rag_context": json.dumps(rag_context, indent=2, default=str),
                "patient_info": json.dumps(patient_info, indent=2, default=str),
            }
        )
