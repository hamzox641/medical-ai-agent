"""
Conversation Manager - Manages conversation history for chatbot
"""

from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class ConversationManager:
    """
    Manages conversation history for multiple sessions
    """
    
    def __init__(self):
        """Initialize conversation manager"""
        self.conversations: Dict[str, List[Dict[str, str]]] = {}
        logger.info("ConversationManager initialized")
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> None:
        """
        Add message to conversation history
        
        Args:
            session_id: Unique session identifier
            role: Message role ('user' or 'assistant')
            content: Message content
        """
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        self.conversations[session_id].append({
            'role': role,
            'content': content
        })
        
        logger.debug(f"Added {role} message to session {session_id}")
    
    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """
        Get conversation history for session
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of messages [{'role': '...', 'content': '...'}]
        """
        return self.conversations.get(session_id, [])
    
    def clear_history(self, session_id: str) -> None:
        """
        Clear conversation history for session
        
        Args:
            session_id: Session identifier
        """
        if session_id in self.conversations:
            del self.conversations[session_id]
            logger.debug(f"Cleared history for session {session_id}")
    
    def get_all_sessions(self) -> List[str]:
        """
        Get list of all active session IDs
        
        Returns:
            List of session IDs
        """
        return list(self.conversations.keys())

