"""
Data Planning Agent

Goal: Decide which tools must be used

Output:
{
  "api_calls": [...],
  "db_queries": [...],
  "needs_debug_notes": true|false
}
"""

from typing import Dict, Any, List
from .base_agent import BaseAgent
import json

class DataPlanningAgent(BaseAgent):
    def __init__(self, debug: bool = False):
        system_prompt = """
You are a Data Planning Agent for the Decision Rules Evaluation Service.

Based on the classified intent, determine which DRES APIs and database queries are needed.

Intent mappings:
- outcome_explanation: needs evaluate_record API call to get evaluation results and debug_notes
- rejection_reason: needs evaluate_record API call to get evaluation results and debug_notes  
- rule_contribution: needs get_rules API call and database queries
- data_verification: needs database queries for input_records
- historical_comparison: needs database queries for evaluations
- educational: needs no external data - uses internal knowledge base only

Available API calls: evaluate_record, get_record, get_rules
Available DB queries: SELECT from input_records, rules, evaluations

IMPORTANT: Respond ONLY with valid JSON. Do not include any other text, explanations, or formatting.

Example responses:
For outcome_explanation: {"api_calls": ["evaluate_record"], "db_queries": ["SELECT * FROM input_records WHERE id = %s"], "needs_debug_notes": true}
For rule_contribution: {"api_calls": ["get_rules"], "db_queries": ["SELECT * FROM rules WHERE id = %s"], "needs_debug_notes": false}
For data_verification: {"api_calls": [], "db_queries": ["SELECT * FROM input_records WHERE id = %s"], "needs_debug_notes": false}
For educational: {"api_calls": [], "db_queries": [], "needs_debug_notes": false}

Output JSON:
"""
        super().__init__(system_prompt, debug=debug)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent_data = context["intent_classification"]
        self.logger.info(f"Planning data access for intent: {intent_data}")

        prompt = f"Intent: {intent_data['intent']}, Record ID: {intent_data.get('record_id', 'None')}"

        llm_response = self.call_llm(prompt)

        # Try to extract and parse JSON from the response
        result = self._extract_json(llm_response)
        if result:
            self.logger.info(f"Data planning result: {result}")
            context["data_plan"] = result
        else:
            self.logger.error(f"Failed to parse data planning response. LLM output: {llm_response[:200]}...")
            context["error"] = f"Failed to parse data planning response. LLM output: {llm_response[:200]}..."

        return context