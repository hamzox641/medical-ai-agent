"""Refactored LangChain-based LLM service exports."""

from apps.llm_service.chains.chat_chain import ChatChain
from apps.llm_service.chains.report_chain import ReportChain
from apps.llm_service.client import LLMClient

default_app_config = "medical_agent_backend.apps.llm_service.apps.LLMServiceConfig"

__all__ = ["ChatChain", "LLMClient", "ReportChain"]
