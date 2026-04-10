"""
Django App Configuration for LLM Service
"""

from django.apps import AppConfig
import logging

logger = logging.getLogger(__name__)


class LLMServiceConfig(AppConfig):
    """Configuration for LLM Service app"""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'medical_agent_backend.apps.llm_service'
    verbose_name = "LLM Service"
    
    def ready(self):
        """Called when Django starts"""
        logger.info("LLM Service app loaded")
