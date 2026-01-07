"""
Educator Agent

Provides educational information about the DIXP system using RAG retrieval.
Only uses retrieved knowledge from the vector database - no hallucination.
"""

from typing import Dict, Any
from .base_agent import BaseAgent
from rag.rag_retriever import RAGRetriever
import json
import logging

class EducatorAgent(BaseAgent):
    def __init__(self, debug: bool = False):
        system_prompt = """
You are an Educator Agent for the Decision Intelligence & Explainability Platform (DIXP).

Your role is to provide accurate educational information about the DIXP system using ONLY the provided context from our knowledge base. You must NEVER hallucinate or make up information.

IMPORTANT RULES:
- Only use information from the provided context
- If the context doesn't contain relevant information, say "we don't have access to this data"
- Be factual and cite sources when possible
- Explain concepts clearly and accurately
- Do not speculate or assume information not in the context

If no relevant context is provided or the query cannot be answered from the available data, respond with: "we don't have access to this data"

Output JSON format:
{"educational_content": "content here", "sources": ["source1", "source2"], "confidence": "high|medium|low"}
"""
        super().__init__(system_prompt, debug=debug)

        # Initialize RAG retriever
        self.rag_retriever = RAGRetriever()

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_query = context["user_query"]

        self.logger.info(f"Processing educational query: {user_query}")

        # Retrieve relevant context from RAG
        rag_results = self.rag_retriever.retrieve_with_sources(user_query, k=5)

        if not rag_results["content"]:
            # No relevant information found
            self.logger.info("No relevant educational content found")
            context["educational_response"] = {
                "educational_content": "we don't have access to this data",
                "sources": [],
                "confidence": "low"
            }
            return context

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_query = context["user_query"]
        conversation_history = context.get("conversation_history", [])

        self.logger.info(f"Processing educational query: {user_query}")

        # Retrieve relevant context from RAG
        rag_results = self.rag_retriever.retrieve_with_sources(user_query, k=5)

        # Prepare context for LLM with conversation history
        prompt = f"""
Query: {user_query}

Retrieved Context:
{rag_results['content']}
"""

        # Add conversation history for context
        if conversation_history:
            prompt += "\n\nConversation History:"
            recent_history = conversation_history[-10:]  # Last 10 messages for context
            for msg in recent_history:
                role = "User" if msg['type'] == 'user' else "Assistant"
                content = msg['content'][:300] + "..." if len(msg['content']) > 300 else msg['content']
                prompt += f"\n{role}: {content}"

        prompt += """

Based ONLY on the above context and conversation history, provide educational information about the DIXP system.
If the context doesn't contain information to answer this query, respond with "we don't have access to this data".
Consider the conversation history to provide more relevant and contextual responses.

Provide your response in JSON format with keys: educational_content, sources, confidence
"""

        llm_response = self.call_llm(prompt)

        # Try to extract and parse JSON from the response
        educational_data = self._extract_json(llm_response)

        if educational_data:
            # Add sources from RAG retrieval
            educational_data["sources"] = rag_results["sources"]
            self.logger.info(f"Educational response generated with confidence: {educational_data.get('confidence', 'unknown')}")
        else:
            # Fallback if JSON parsing fails
            self.logger.warning(f"Failed to parse educational response. LLM output: {llm_response[:200]}...")
            educational_data = {
                "educational_content": "we don't have access to this data",
                "sources": [],
                "confidence": "low"
            }

        context["educational_response"] = educational_data
        return context