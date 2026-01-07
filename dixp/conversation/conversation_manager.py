"""
Conversation History Management

Handles storage and retrieval of conversation history for context-aware queries.
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import psycopg2
import psycopg2.extras
import logging
from config import Config

class ConversationManager:
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self.db_config = config.get('database', {})

        # Conversation settings
        self.max_history_length = 50  # Maximum messages to keep in context
        self.max_age_days = 7  # Maximum age of conversations in days

    def _get_connection(self):
        """Get database connection."""
        try:
            return psycopg2.connect(
                host=self.db_config.get('host', 'localhost'),
                port=self.db_config.get('port', 5432),
                database=self.db_config.get('database', 'dixp'),
                user=self.db_config.get('user', 'dixp'),
                password=self.db_config.get('password', ''),
                sslmode=self.db_config.get('ssl_mode', 'disable')
            )
        except Exception as e:
            self.logger.error(f"Failed to connect to database: {e}")
            return None

    def initialize_tables(self):
        """Create conversation tables if they don't exist."""
        conn = self._get_connection()
        if not conn:
            return False

        try:
            with conn.cursor() as cursor:
                # Create conversations table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        id VARCHAR(36) PRIMARY KEY,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        user_id VARCHAR(255),
                        title VARCHAR(500),
                        metadata JSONB DEFAULT '{}'
                    )
                """)

                # Create messages table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS conversation_messages (
                        id SERIAL PRIMARY KEY,
                        conversation_id VARCHAR(36) REFERENCES conversations(id) ON DELETE CASCADE,
                        message_type VARCHAR(20) CHECK (message_type IN ('user', 'assistant')),
                        content TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        metadata JSONB DEFAULT '{}',
                        INDEX idx_conversation_timestamp (conversation_id, timestamp)
                    )
                """)

                # Create indexes for better performance
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_conversations_updated_at
                    ON conversations(updated_at)
                """)

                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_messages_conversation_timestamp
                    ON conversation_messages(conversation_id, timestamp)
                """)

                conn.commit()
                self.logger.info("Conversation tables initialized successfully")
                return True

        except Exception as e:
            self.logger.error(f"Failed to initialize conversation tables: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def create_conversation(self, user_id: Optional[str] = None, title: Optional[str] = None) -> str:
        """Create a new conversation and return its ID."""
        conversation_id = str(uuid.uuid4())
        conn = self._get_connection()
        if not conn:
            return conversation_id  # Return ID even if DB fails

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO conversations (id, user_id, title)
                    VALUES (%s, %s, %s)
                """, (conversation_id, user_id, title or "New Conversation"))

                conn.commit()
                self.logger.info(f"Created conversation: {conversation_id}")
                return conversation_id

        except Exception as e:
            self.logger.error(f"Failed to create conversation: {e}")
            conn.rollback()
            return conversation_id
        finally:
            conn.close()

    def add_message(self, conversation_id: str, message_type: str, content: str,
                   metadata: Optional[Dict] = None) -> bool:
        """Add a message to a conversation."""
        conn = self._get_connection()
        if not conn:
            return False

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO conversation_messages (conversation_id, message_type, content, metadata)
                    VALUES (%s, %s, %s, %s)
                """, (conversation_id, message_type, content, json.dumps(metadata or {})))

                # Update conversation timestamp
                cursor.execute("""
                    UPDATE conversations
                    SET updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                """, (conversation_id,))

                conn.commit()
                self.logger.debug(f"Added {message_type} message to conversation: {conversation_id}")
                return True

        except Exception as e:
            self.logger.error(f"Failed to add message to conversation: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_conversation_history(self, conversation_id: str, limit: Optional[int] = None) -> List[Dict]:
        """Get conversation history for context."""
        conn = self._get_connection()
        if not conn:
            return []

        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                limit_clause = f"LIMIT {limit}" if limit else ""

                cursor.execute(f"""
                    SELECT message_type, content, timestamp, metadata
                    FROM conversation_messages
                    WHERE conversation_id = %s
                    ORDER BY timestamp ASC
                    {limit_clause}
                """, (conversation_id,))

                messages = []
                for row in cursor.fetchall():
                    messages.append({
                        'type': row['message_type'],
                        'content': row['content'],
                        'timestamp': row['timestamp'].isoformat() if row['timestamp'] else None,
                        'metadata': row['metadata'] or {}
                    })

                return messages[-self.max_history_length:]  # Return last N messages

        except Exception as e:
            self.logger.error(f"Failed to get conversation history: {e}")
            return []
        finally:
            conn.close()

    def get_recent_conversations(self, user_id: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Get recent conversations for a user."""
        conn = self._get_connection()
        if not conn:
            return []

        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                if user_id:
                    cursor.execute("""
                        SELECT id, title, created_at, updated_at, metadata
                        FROM conversations
                        WHERE user_id = %s
                        ORDER BY updated_at DESC
                        LIMIT %s
                    """, (user_id, limit))
                else:
                    cursor.execute("""
                        SELECT id, title, created_at, updated_at, metadata
                        FROM conversations
                        ORDER BY updated_at DESC
                        LIMIT %s
                    """, (limit,))

                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'id': row['id'],
                        'title': row['title'],
                        'created_at': row['created_at'].isoformat() if row['created_at'] else None,
                        'updated_at': row['updated_at'].isoformat() if row['updated_at'] else None,
                        'metadata': row['metadata'] or {}
                    })

                return conversations

        except Exception as e:
            self.logger.error(f"Failed to get recent conversations: {e}")
            return []
        finally:
            conn.close()

    def cleanup_old_conversations(self) -> int:
        """Clean up conversations older than max_age_days."""
        conn = self._get_connection()
        if not conn:
            return 0

        try:
            cutoff_date = datetime.now() - timedelta(days=self.max_age_days)

            with conn.cursor() as cursor:
                # Delete old conversations (messages will be deleted via CASCADE)
                cursor.execute("""
                    DELETE FROM conversations
                    WHERE updated_at < %s
                """, (cutoff_date,))

                deleted_count = cursor.rowcount
                conn.commit()

                self.logger.info(f"Cleaned up {deleted_count} old conversations")
                return deleted_count

        except Exception as e:
            self.logger.error(f"Failed to cleanup old conversations: {e}")
            conn.rollback()
            return 0
        finally:
            conn.close()

    def format_history_for_context(self, conversation_id: str) -> str:
        """Format conversation history for inclusion in LLM context."""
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
        """Update conversation title based on first user message."""
        conn = self._get_connection()
        if not conn:
            return False

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE conversations
                    SET title = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                """, (title, conversation_id))

                conn.commit()
                return cursor.rowcount > 0

        except Exception as e:
            self.logger.error(f"Failed to update conversation title: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()