"""
Intent Classification Agent

Goal: Understand what the user is asking

Output (JSON only):
{
  "intent": "...",
  "record_id": "...",
  "confidence": "high|medium|low"
}
"""

import json
from typing import Dict, Any
from .base_agent import BaseAgent

class IntentClassificationAgent(BaseAgent):
    def __init__(self, debug: bool = False):
        system_prompt = """
You are an Intent Classification Agent for the Decision Rules Evaluation Service.

Your task is to analyze user queries and classify their intent into one of:
- outcome_explanation
- rejection_reason  
- rule_contribution
- data_verification
- historical_comparison
- educational

Extract any record_id mentioned (look for numbers, IDs, or references).

Educational queries include:
- Questions about how the system works
- Questions about system architecture
- Questions about rules and processes
- Questions about system capabilities
- "What is...", "How does...", "Explain...", "Tell me about..." type questions

IMPORTANT: Respond ONLY with valid JSON. Do not include any other text, explanations, or formatting.

Example responses:
{"intent": "outcome_explanation", "record_id": "12345", "confidence": "high"}
{"intent": "rejection_reason", "record_id": null, "confidence": "medium"}

Output JSON:
"""
        super().__init__(system_prompt, debug=debug)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_query = context["user_query"]
        conversation_history = context.get("conversation_history", [])

        self.logger.info(f"Processing query: {user_query}")

        # Build prompt with conversation context
        prompt = f"Classify this query: {user_query}"

        # Add conversation history for context (last 5 exchanges)
        if conversation_history:
            prompt += "\n\nConversation History:"
            recent_history = conversation_history[-10:]  # Last 10 messages for context
            for msg in recent_history:
                role = "User" if msg['type'] == 'user' else "Assistant"
                prompt += f"\n{role}: {msg['content'][:200]}..." if len(msg['content']) > 200 else f"\n{role}: {msg['content']}"

        llm_response = self.call_llm(prompt)

        # Try to extract and parse JSON from the response
        result = self._extract_json(llm_response)
        if result:
            self.logger.info(f"Intent classification result: {result}")
            context["intent_classification"] = result
        else:
            self.logger.error(f"Failed to parse intent classification response. LLM output: {llm_response[:200]}...")
            context["error"] = f"Failed to parse intent classification response. LLM output: {llm_response[:200]}..."

        return context