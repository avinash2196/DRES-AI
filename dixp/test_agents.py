#!/usr/bin/env python3
"""
Test individual agents
"""
import sys
sys.path.append('.')

from agents.intent_classification_agent import IntentClassificationAgent
from agents.data_planning_agent import DataPlanningAgent

# Test intent classification
intent_agent = IntentClassificationAgent(debug=True)
context = {"user_query": "Why was record 123 rejected?"}
result = intent_agent.process(context)
print("Intent classification result:", result)

if "intent_classification" in result:
    # Test data planning
    data_agent = DataPlanningAgent(debug=True)
    result = data_agent.process(result)
    print("Data planning result:", result)