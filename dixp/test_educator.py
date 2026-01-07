"""
Test Educator Agent

Tests the educator agent with RAG retrieval functionality.
"""

import requests
import json

def test_educator_agent():
    """Test the educator agent with various educational queries"""

    test_queries = [
        "What is DIXP?",
        "How does the system work?",
        "What are the decision rules?",
        "Tell me about the architecture",
        "What is a non-existent feature?"  # Should return "we don't have access to this data"
    ]

    print("Testing Educator Agent with RAG")
    print("=" * 50)

    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 30)

        try:
            response = requests.post('http://localhost:5000/query',
                                   json={'query': query},
                                   timeout=30)

            print(f"Status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print(f"Content: {data.get('educational_content', 'N/A')[:200]}...")
                print(f"Sources: {data.get('sources', [])}")
                print(f"Confidence: {data.get('confidence', 'N/A')}")
            else:
                print(f"Error: {response.text}")

        except Exception as e:
            print(f"Request failed: {e}")

    print("\n" + "=" * 50)
    print("Educator Agent Testing Complete")

if __name__ == "__main__":
    test_educator_agent()