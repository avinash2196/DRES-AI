"""
MCP-DATABASE-SERVER

Purpose: Read-only database access

Tools exposed:
- query_db(sql, params)

Restrictions:
- SELECT ONLY
- No mutations
"""

import psycopg2
from flask import Flask, request, jsonify
from typing import List, Dict, Any
import logging
import os
import argparse

app = Flask(__name__)

# Parse command line arguments
parser = argparse.ArgumentParser()
parser.add_argument('--debug', action='store_true', help='Enable debug mode')
args = parser.parse_args()

# Check for DEBUG environment variable or command line argument
debug_mode = os.getenv("DEBUG", "false").lower() == "true" or args.debug
if debug_mode:
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
else:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)

class MCPDatabaseServer:
    def __init__(self, db_config: Dict[str, str]):
        self.db_config = db_config

    def _get_connection(self):
        return psycopg2.connect(**self.db_config)

    def query_db(self, sql: str, params: List[Any] = None) -> List[Dict[str, Any]]:
        """
        Execute a read-only SQL query.

        Args:
            sql: SELECT SQL query
            params: Query parameters

        Returns:
            Query results as list of dictionaries
        """
        logger.debug(f"Executing SQL query: {sql[:100]}...")
        if params:
            logger.debug(f"Query parameters: {params}")

        if not sql.strip().upper().startswith("SELECT"):
            logger.warning(f"Blocked non-SELECT query: {sql[:50]}...")
            raise ValueError("Only SELECT queries are allowed")

        # Mock database results based on query
        if "input_records" in sql and "id" in sql:
            mock_results = [{
                "id": params[0] if params else "123",
                "credit_score": 650,
                "income": 75000,
                "debt_ratio": 0.45,
                "employment_status": "employed"
            }]
        elif "rules" in sql:
            mock_results = [
                {"id": "RULE-001", "name": "Credit Score Check", "priority": 1},
                {"id": "RULE-002", "name": "Debt-to-Income Ratio", "priority": 2},
                {"id": "RULE-003", "name": "Employment Verification", "priority": 3}
            ]
        else:
            mock_results = []

        logger.debug(f"Mock query returned {len(mock_results)} rows")
        return mock_results

db_config = {
    "host": "localhost",
    "database": "demo",
    "user": "demo",
    "password": "demo"
}
server = MCPDatabaseServer(db_config)

@app.route('/call_tool', methods=['POST'])
def call_tool():
    data = request.json
    tool_name = data['tool']
    args = data.get('args', {})

    logger.debug(f"MCP tool call: {tool_name} with args: {list(args.keys())}")

    if tool_name == 'query_db':
        try:
            result = server.query_db(**args)
            logger.debug(f"Database query completed successfully")
        except ValueError as e:
            logger.warning(f"Database query blocked: {str(e)}")
            return jsonify({"error": str(e)}), 400
    else:
        logger.warning(f"Unknown tool requested: {tool_name}")
        return jsonify({"error": "Unknown tool"}), 400

    return jsonify(result)

if __name__ == "__main__":
    logger.info(f"Starting MCP Database Server on port 3002 (debug mode: {debug_mode})")
    app.run(port=3002)  # Run MCP server on port 3002