from django.apps import AppConfig
import logging

logger = logging.getLogger(__name__)


class RagSystemConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.rag_system'
    verbose_name = 'RAG System'

    def ready(self):
        """Called when Django starts"""
        logger.info("RAG System app loaded")

