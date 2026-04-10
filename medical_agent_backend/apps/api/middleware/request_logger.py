"""
Middleware pour logger toutes les requêtes entrantes
"""
import logging
import time

logger = logging.getLogger(__name__)


class RequestLoggerMiddleware:
    """
    Middleware pour logger toutes les requêtes HTTP
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        # Log avant le traitement
        start_time = time.time()
        
        logger.info("=" * 80)
        logger.info("HTTP REQUEST RECEIVED")
        logger.info("=" * 80)
        logger.info(f"[REQUEST] Method: {request.method}")
        logger.info(f"[REQUEST] Path: {request.path}")
        logger.info(f"[REQUEST] Full path: {request.get_full_path()}")
        logger.info(f"[REQUEST] Query string: {request.META.get('QUERY_STRING', '')}")
        logger.info(f"[REQUEST] Remote addr: {request.META.get('REMOTE_ADDR', 'N/A')}")
        logger.info(f"[REQUEST] Host: {request.META.get('HTTP_HOST', 'N/A')}")
        logger.info(f"[REQUEST] User agent: {request.META.get('HTTP_USER_AGENT', 'N/A')}")
        logger.info(f"[REQUEST] Referer: {request.META.get('HTTP_REFERER', 'N/A')}")
        logger.info("=" * 80)
        
        # Traiter la requête
        response = self.get_response(request)
        
        # Log après le traitement
        duration = time.time() - start_time
        logger.info(f"[RESPONSE] Status: {response.status_code}, Duration: {duration:.3f}s")
        logger.info("=" * 80)
        
        return response

