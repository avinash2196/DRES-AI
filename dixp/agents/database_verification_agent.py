"""
Database Verification Agent

Goal: Verify inputs and configuration

Responsibilities:
- Fetch: input record, active rule version, rule definitions, historical evaluations (if needed)

Rules: No inference, No assumptions
"""

from typing import Dict, Any
import logging

class DatabaseVerificationAgent:
    def __init__(self, db_client):
        self.db_client = db_client
        self.logger = logging.getLogger(self.__class__.__name__)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        data_plan = context["data_plan"]
        record_id = context["intent_classification"]["record_id"]
        
        self.logger.info(f"Executing database queries: {data_plan['db_queries']}")
        
        verification_data = {}

        for query in data_plan["db_queries"]:
            self.logger.debug(f"Executing query: {query}")
            if "input_records" in query and record_id:
                result = self.db_client.query_db(query, [record_id])
                verification_data["input_record"] = result
                self.logger.info(f"Found {len(result)} input records")
            elif "rules" in query:
                result = self.db_client.query_db(query)
                verification_data["rules"] = result
                self.logger.info(f"Found {len(result)} rules")
            elif "evaluations" in query and record_id:
                result = self.db_client.query_db(query, [record_id])
                verification_data["historical_evaluations"] = result
                self.logger.info(f"Found {len(result)} historical evaluations")

        context["verification_data"] = verification_data
        return context