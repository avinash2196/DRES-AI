"""
Main application entry point for DIXP
"""

from flask import Flask, request, jsonify
from orchestrator.orchestrator import Orchestrator
from conversation import ConversationManager, InMemoryConversationStore
import os
import argparse
import logging
import json

app = Flask(__name__)

# Parse command line arguments
parser = argparse.ArgumentParser()
parser.add_argument('--debug', action='store_true', help='Enable debug mode')
args = parser.parse_args()

# Check for DEBUG environment variable or command line argument
debug_mode = os.getenv("DEBUG", "false").lower() == "true" or args.debug

# Setup logging
logging.basicConfig(
    level=logging.DEBUG if debug_mode else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize orchestrator
orchestrator = Orchestrator(debug=debug_mode)

# Initialize conversation manager
try:
    from config.config import Config
    config = Config()
    conversation_manager = ConversationManager(config)
    # Try to initialize database tables
    if not conversation_manager.initialize_tables():
        logger.warning("Failed to initialize conversation tables, using in-memory storage")
        conversation_manager = InMemoryConversationStore()
except Exception as e:
    logger.warning(f"Failed to initialize database conversation manager: {e}, using in-memory storage")
    conversation_manager = InMemoryConversationStore()

logger.info("Conversation manager initialized successfully")

@app.route('/query', methods=['POST'])
def handle_query():
    data = request.json
    user_query = data.get('query')
    conversation_id = data.get('conversation_id')

    if not user_query:
        return jsonify({"error": "Query is required"}), 400

    # Create new conversation if not provided
    if not conversation_id:
        conversation_id = conversation_manager.create_conversation()
        logger.info(f"Created new conversation: {conversation_id}")

    try:
        # Add user message to conversation history
        conversation_manager.add_message(conversation_id, 'user', user_query)

        # Get conversation history for context
        history = conversation_manager.get_conversation_history(conversation_id)

        # Process query with conversation context
        result = orchestrator.process_query(user_query, conversation_id, history)

        if isinstance(result, dict):
            if "error" in result:
                # Still add the error response to conversation for context
                conversation_manager.add_message(conversation_id, 'assistant', f"Error: {result['error']}", {'error': True})
                return jsonify(result), 400

            # Add successful response to conversation
            response_content = json.dumps(result, indent=2) if isinstance(result, dict) else str(result)
            conversation_manager.add_message(conversation_id, 'assistant', response_content, {'success': True})

            # Include conversation_id in response
            result['conversation_id'] = conversation_id
            return jsonify(result)
        else:
            # Handle string responses
            conversation_manager.add_message(conversation_id, 'assistant', str(result))
            return jsonify({
                "response": result,
                "conversation_id": conversation_id
            })

    except Exception as e:
        error_msg = f"Internal server error: {str(e)}"
        logger.error(error_msg)
        # Add error to conversation history
        if conversation_id:
            conversation_manager.add_message(conversation_id, 'assistant', error_msg, {'error': True})
        return jsonify({"error": error_msg, "conversation_id": conversation_id}), 500

@app.route('/conversations', methods=['GET'])
def get_conversations():
    """Get recent conversations."""
    user_id = request.args.get('user_id')
    limit = int(request.args.get('limit', 10))

    try:
        conversations = conversation_manager.get_recent_conversations(user_id, limit)
        return jsonify({"conversations": conversations})
    except Exception as e:
        logger.error(f"Failed to get conversations: {e}")
        return jsonify({"error": "Failed to retrieve conversations"}), 500

@app.route('/conversations/<conversation_id>', methods=['GET'])
def get_conversation_history(conversation_id):
    """Get conversation history."""
    try:
        history = conversation_manager.get_conversation_history(conversation_id)
        return jsonify({"conversation_id": conversation_id, "history": history})
    except Exception as e:
        logger.error(f"Failed to get conversation history: {e}")
        return jsonify({"error": "Failed to retrieve conversation history"}), 500

@app.route('/conversations/<conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """Delete a conversation (not implemented for in-memory store)."""
    # For database-backed storage, implement deletion
    # For now, just return success
    return jsonify({"message": "Conversation deletion not implemented"}), 501

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "conversation_manager": "available",
        "orchestrator": "ready"
    })

if __name__ == "__main__":
    print(f"Starting DIXP API server (debug mode: {debug_mode})")
    print("Orchestrator initialized, starting Flask app...")
    app.run(port=5000, debug=debug_mode)