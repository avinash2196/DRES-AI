"""
Debug test script for DIXP
"""

from orchestrator.orchestrator import Orchestrator
import logging

def test_debug_mode():
    print("Testing DIXP in debug mode...")
    
    # Enable debug logging
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Create orchestrator in debug mode
    orchestrator = Orchestrator(debug=True)
    
    # Test query
    test_query = "Why was record 123 rejected?"
    print(f"\nProcessing query: {test_query}")
    
    result = orchestrator.process_query(test_query)
    print(f"\nFinal result:\n{result}")

if __name__ == "__main__":
    test_debug_mode()