"""
MCP-DRES-SERVER

Purpose: Call DRES APIs

Tools exposed:
- evaluate_record(record_id | payload)
- get_record(record_id)
- get_rules()
"""

import requests
from flask import Flask, request, jsonify
from typing import Dict, Any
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

class MCPDRESServer:
    def __init__(self, dres_base_url: str):
        self.dres_base_url = dres_base_url

    def evaluate_record(self, record_id: str = None, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Evaluate a record using DRES API.

        Args:
            record_id: Optional record ID
            payload: Optional payload for evaluation

        Returns:
            Evaluation result with decision_status, classification, rule_version, debug_notes
        """
        logger.debug(f"Evaluating record: {record_id or 'from payload'}")
        
        # Mock evaluation result for demo purposes
        mock_result = {
            "decision_status": "REJECTED",
            "classification": "HIGH_RISK",
            "rule_version": "v2.1",
            "debug_notes": [
                "Rule RULE-001 failed: Credit score 650 < minimum 700",
                "Rule RULE-002 failed: Debt-to-income ratio 45% > maximum 40%",
                "Rule RULE-003 passed: Employment status verified",
                "Override applied: Manual review required for borderline cases"
            ],
            "evaluation_timestamp": "2024-01-06T23:30:00Z",
            "record_id": record_id or payload.get("record_id") if payload else None
        }
        
        logger.debug(f"Mock evaluation result: {mock_result}")
        return mock_result

    def get_record(self, record_id: str) -> Dict[str, Any]:
        """
        Get a record by ID.

        Args:
            record_id: Record ID

        Returns:
            Record data
        """
        logger.debug(f"Getting record: {record_id}")
        
        # Mock record data
        mock_record = {
            "record_id": record_id,
            "credit_score": 650,
            "income": 75000,
            "debt_ratio": 0.45,
            "employment_status": "employed",
            "created_date": "2024-01-01"
        }
        
        logger.debug(f"Mock record data retrieved for: {record_id}")
        return mock_record

    def get_rules(self) -> Dict[str, Any]:
        """
        Get all rules.

        Returns:
            Rules data
        """
        logger.debug("Getting all rules")
        
        # Mock rules data
        mock_rules = {
            "rules": [
                {
                    "id": "RULE-001",
                    "name": "Credit Score Check",
                    "description": "Minimum credit score of 700 required",
                    "priority": 1
                },
                {
                    "id": "RULE-002", 
                    "name": "Debt-to-Income Ratio",
                    "description": "Maximum debt-to-income ratio of 40%",
                    "priority": 2
                },
                {
                    "id": "RULE-003",
                    "name": "Employment Verification",
                    "description": "Employment status must be verified",
                    "priority": 3
                }
            ]
        }
        
        logger.debug(f"Retrieved {len(mock_rules['rules'])} rules")
        return mock_rules

server = MCPDRESServer("http://localhost:8000")  # Assuming DRES runs on port 8000

@app.route('/call_tool', methods=['POST'])
def call_tool():
    try:
        data = request.json
        tool_name = data['tool']
        args = data.get('args', {})

        print(f"MCP tool call: {tool_name} with args: {args}")

        if tool_name == 'evaluate_record':
            result = server.evaluate_record(**args)
        elif tool_name == 'get_record':
            result = server.get_record(**args)
        elif tool_name == 'get_rules':
            result = server.get_rules()
        else:
            return jsonify({"error": "Unknown tool"}), 400

        print(f"Tool {tool_name} completed successfully")
        return jsonify(result)
    except Exception as e:
        print(f"Error in call_tool: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    logger.info(f"Starting MCP DRES Server on port 3001 (debug mode: {debug_mode})")
    app.run(port=3001)  # Run MCP server on port 3001