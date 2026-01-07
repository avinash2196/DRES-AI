"""
Trace Analysis Agent

Goal: Analyze debug_notes

Responsibilities:
- Identify: failed rules, override rules, threshold breaches, scoring contributors
- Rank factors by impact

Rules: Evidence-based only, Use rule priority + execution_order
"""

from typing import Dict, Any, List
from .base_agent import BaseAgent
import json

class TraceAnalysisAgent(BaseAgent):
    def __init__(self, debug: bool = False):
        system_prompt = """
You are a Trace Analysis Agent for the Decision Rules Evaluation Service.

Analyze the debug_notes from the evaluation to identify:
- failed rules
- override rules  
- threshold breaches
- scoring contributors

Rank factors by impact using rule priority and execution order.

Be evidence-based only.

IMPORTANT: Respond ONLY with valid JSON. Do not include any other text, explanations, or formatting.

Example response:
{"factors": [{"type": "failed_rule", "description": "Credit score below minimum threshold of 650", "impact": "high"}]}

Output JSON:
"""
        super().__init__(system_prompt, debug=debug)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if "evaluation" not in context or "debug_notes" not in context["evaluation"]:
            self.logger.warning("Insufficient execution trace to explain outcome.")
            context["error"] = "Insufficient execution trace to explain outcome."
            return context

        debug_notes = context["evaluation"]["debug_notes"]
        self.logger.info(f"Analyzing debug notes: {debug_notes}")

        prompt = f"Analyze these debug notes: {debug_notes}"

        llm_response = self.call_llm(prompt)

        # Try to extract and parse JSON from the response
        result = self._extract_json(llm_response)
        if result:
            self.logger.info(f"Trace analysis result: {result}")
            context["trace_analysis"] = result
        else:
            self.logger.error(f"Failed to parse trace analysis response. LLM output: {llm_response[:200]}...")
            context["error"] = f"Failed to parse trace analysis response. LLM output: {llm_response[:200]}..."

        return context