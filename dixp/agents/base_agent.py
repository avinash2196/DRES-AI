"""
Base Agent class with LLM integration
"""

import openai
import json
from typing import Dict, Any
from dotenv import load_dotenv
import os
import logging

class BaseAgent:
    def __init__(self, system_prompt: str, model: str = "gpt-4", debug: bool = False):
        # Load environment variables from .env file
        load_dotenv()
        
        # Get OpenAI API key from environment
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables. Please set it in a .env file.")
        
        openai.api_key = api_key
        self.system_prompt = system_prompt
        self.model = model
        self.debug = debug
        self.logger = logging.getLogger(self.__class__.__name__)
        
        if debug:
            logging.basicConfig(level=logging.DEBUG, format='%(name)s - %(levelname)s - %(message)s')
            self.logger.setLevel(logging.DEBUG)
        else:
            self.logger.setLevel(logging.INFO)

    def call_llm(self, user_message: str) -> str:
        self.logger.debug(f"Calling LLM with message: {user_message[:100]}...")
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.1  # Low temperature for deterministic responses
            )
            result = response.choices[0].message.content
            self.logger.debug(f"LLM response: {result[:200]}...")
            return result
        except Exception as e:
            self.logger.error(f"Error calling LLM: {str(e)}")
            return f"Error calling LLM: {str(e)}"

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("Subclasses must implement process method")

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract and parse JSON from LLM response, handling various formats."""
        import re
        
        # First try direct parsing
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON-like content with regex
        json_pattern = r'\{.*\}'
        matches = re.findall(json_pattern, text, re.DOTALL)
        
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue
        
        # Try to find content between ```json and ```
        json_block_pattern = r'```json\s*(.*?)\s*```'
        json_blocks = re.findall(json_block_pattern, text, re.DOTALL | re.IGNORECASE)
        
        for block in json_blocks:
            try:
                return json.loads(block.strip())
            except json.JSONDecodeError:
                continue
        
        return None