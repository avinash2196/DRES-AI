"""
Explainability Agent

Goal: Produce final user explanation

Responsibilities:
- Generate: clear summary, business explanation, technical explanation
- Cite: rule IDs, trace entries, DB fields

Rules:
- NEVER say "AI decided"
- ALWAYS say "system evaluation shows..."
- If data is missing, say so explicitly
"""

from typing import Dict, Any
from .base_agent import BaseAgent
import json

class ExplainabilityAgent(BaseAgent):
    def __init__(self, debug: bool = False):
        system_prompt = """
You are an Explainability Agent for the Decision Rules Evaluation Service.

Generate clear, factual explanations citing rule IDs, trace entries, DB fields.

NEVER say "AI decided" - always say "system evaluation shows..."

If data is missing, state it explicitly.

IMPORTANT: Respond ONLY with valid JSON. Do not include any other text, explanations, or formatting.

Example response:
{"decision_outcome": "REJECTED", "summary": "The system evaluation shows a REJECTED decision", "key_contributing_factors": ["Credit score too low"], "supporting_evidence": ["Rule ID: RULE-001"], "technical_notes": ["Evaluation timestamp: 2024-01-06T10:30:00Z"]}

Output JSON:
"""
        super().__init__(system_prompt, debug=debug)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if "error" in context:
            self.logger.warning(f"Skipping explainability due to previous error: {context['error']}")
            return context

        intent = context.get("intent_classification", {}).get("intent", "")
        evaluation = context.get("evaluation", {})
        trace_analysis = context.get("trace_analysis", {})
        verification_data = context.get("verification_data", {})
        conversation_history = context.get("conversation_history", [])

        self.logger.info(f"Generating final explanation for intent: {intent}")

        # Build conversation context
        conversation_context = ""
        if conversation_history:
            conversation_context = "\n\nConversation History:"
            recent_history = conversation_history[-8:]  # Last 8 messages for context
            for msg in recent_history:
                role = "User" if msg['type'] == 'user' else "Assistant"
                content = msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content']
                conversation_context += f"\n{role}: {content}"
            conversation_context += "\n\nCurrent Query Context: Consider the conversation history when generating explanations to provide more relevant and contextual responses."

        if intent == "rule_contribution":
            # For rule contribution queries, focus on explaining the rules
            prompt = f"""
Intent: {intent}
Verification Data: {verification_data}{conversation_context}

Generate an explanation about which rules apply to high-risk applications in JSON format with keys: decision_outcome, summary, key_contributing_factors (list), supporting_evidence (list), technical_notes (list)

Set decision_outcome to "RULE_EXPLANATION" and focus on rule criteria and thresholds.
"""
        elif intent == "data_verification":
            # For data verification queries, focus on presenting the retrieved data
            prompt = f"""
Intent: {intent}
Verification Data: {verification_data}{conversation_context}

Generate a data summary in JSON format with keys: decision_outcome, summary, key_contributing_factors (list), supporting_evidence (list), technical_notes (list)

Set decision_outcome to "DATA_SUMMARY" and summarize the retrieved database records and their key attributes.
"""
        else:
            # For outcome explanation queries, focus on evaluation and trace data
            prompt = f"""
Intent: {intent}
Evaluation: {evaluation}
Trace Analysis: {trace_analysis}
Verification Data: {verification_data}{conversation_context}

Generate the final explanation in JSON format with keys: decision_outcome, summary, key_contributing_factors (list), supporting_evidence (list), technical_notes (list)
"""

        llm_response = self.call_llm(prompt)

        # Try to extract and parse JSON from the response
        explanation = self._extract_json(llm_response)
        if explanation:
            self.logger.info(f"Final explanation generated: {explanation.get('decision_outcome', 'UNKNOWN')}")
            context["final_explanation"] = explanation
        else:
            self.logger.error(f"Failed to parse explanation response. LLM output: {llm_response[:200]}...")
            context["error"] = f"Failed to parse explanation response. LLM output: {llm_response[:200]}..."

        return context