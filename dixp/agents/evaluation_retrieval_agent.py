"""
Evaluation Retrieval Agent

Goal: Fetch system outcome

Responsibilities:
- Call POST /evaluate if needed
- Capture: decision_status, classification, rule_version, debug_notes

Rules: NO interpretation
"""

from typing import Dict, Any
import logging

class EvaluationRetrievalAgent:
    def __init__(self, dres_client):
        self.dres_client = dres_client
        self.logger = logging.getLogger(self.__class__.__name__)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        data_plan = context["data_plan"]
        self.logger.info(f"Checking if evaluation retrieval is needed: {data_plan}")

        api_calls = data_plan.get("api_calls", [])
        if isinstance(api_calls, list) and "evaluate_record" in api_calls:
            record_id = context["intent_classification"].get("record_id")
            if record_id:
                self.logger.info(f"Calling DRES evaluate_record for ID: {record_id}")
                result = self.dres_client.evaluate_record(record_id=record_id)
                self.logger.info(f"Evaluation result: {result}")
                context["evaluation"] = result
            else:
                self.logger.warning("Record ID required for evaluation but not found")
                context["error"] = "Record ID required for evaluation"
        else:
            self.logger.info("Evaluation retrieval not needed for this query")

        return context