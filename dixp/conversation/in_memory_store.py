"""
In-memory conversation storage for when database is not available.
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict
import threading
import logging

class InMemoryConversationStore:
    def __init__(self):
        self.conversations = defaultdict(list)  # conversation_id -> list of messages
        self.conversation_metadata = {}  # conversation_id -> metadata
        self.lock = threading.Lock()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.max_history_length = 50
        self.max_conversations = 1000  # Limit to prevent memory issues

    def create_conversation(self, user_id: Optional[str] = None, title: Optional[str] = None) -> str:
        """Create a new conversation."""
        conversation_id = str(uuid.uuid4())
        with self.lock:
            self.conversation_metadata[conversation_id] = {
                'created_at': datetime.now(),
                'updated_at': datetime.now(),
                'user_id': user_id,
                'title': title or "New Conversation"
            }
            self.conversations[conversation_id] = []
            self.logger.info(f"Created in-memory conversation: {conversation_id}")
        return conversation_id

    def add_message(self, conversation_id: str, message_type: str, content: str,
                   metadata: Optional[Dict] = None) -> bool:
        """Add a message to a conversation."""
        with self.lock:
            if conversation_id not in self.conversations:
                self.logger.warning(f"Conversation {conversation_id} not found, creating it")
                self.create_conversation()

            message = {
                'type': message_type,
                'content': content,
                'timestamp': datetime.now(),
                'metadata': metadata or {}
            }

            self.conversations[conversation_id].append(message)
            self.conversation_metadata[conversation_id]['updated_at'] = datetime.now()

            # Keep only recent messages
            if len(self.conversations[conversation_id]) > self.max_history_length:
                self.conversations[conversation_id] = self.conversations[conversation_id][-self.max_history_length:]

            return True

    def get_conversation_history(self, conversation_id: str, limit: Optional[int] = None) -> List[Dict]:
        """Get conversation history."""
        with self.lock:
            if conversation_id not in self.conversations:
                return []

            messages = self.conversations[conversation_id]
            if limit:
                messages = messages[-limit:]

            # Convert to the expected format
            return [{
                'type': msg['type'],
                'content': msg['content'],
                'timestamp': msg['timestamp'].isoformat(),
                'metadata': msg['metadata']
            } for msg in messages]

    def get_recent_conversations(self, user_id: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Get recent conversations."""
        with self.lock:
            conversations = []
            for conv_id, metadata in self.conversation_metadata.items():
                if not user_id or metadata.get('user_id') == user_id:
                    conversations.append({
                        'id': conv_id,
                        'title': metadata.get('title', 'Untitled'),
                        'created_at': metadata['created_at'].isoformat(),
                        'updated_at': metadata['updated_at'].isoformat(),
                        'metadata': {}
                    })

            # Sort by updated_at descending
            conversations.sort(key=lambda x: x['updated_at'], reverse=True)
            return conversations[:limit]

    def cleanup_old_conversations(self) -> int:
        """Clean up old conversations (not needed for in-memory)."""
        return 0

    def format_history_for_context(self, conversation_id: str) -> str:
        """Format conversation history for LLM context."""
        history = self.get_conversation_history(conversation_id)

        if not history:
            return ""

        formatted_history = "\n## Conversation History:\n"

        for msg in history[-10:]:  # Last 10 messages for context
            role = "User" if msg['type'] == 'user' else "Assistant"
            formatted_history += f"\n{role}: {msg['content']}"

        formatted_history += "\n\nCurrent Query: {user_query}\n"
        return formatted_history

    def update_conversation_title(self, conversation_id: str, title: str) -> bool:
        """Update conversation title."""
        with self.lock:
            if conversation_id in self.conversation_metadata:
                self.conversation_metadata[conversation_id]['title'] = title
                self.conversation_metadata[conversation_id]['updated_at'] = datetime.now()
                return True
            return False