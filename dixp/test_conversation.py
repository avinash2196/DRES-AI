#!/usr/bin/env python3
"""
Test script for conversational history functionality.
"""

import requests
import json
import time

def test_conversation_history():
    """Test the conversation history feature."""
    base_url = "http://localhost:5000"

    # Test 1: Create a new conversation
    print("=== Test 1: New Conversation ===")
    response1 = requests.post(f"{base_url}/query", json={
        "query": "Why was record 123 rejected?"
    })

    if response1.status_code == 200:
        data1 = response1.json()
        conversation_id = data1.get('conversation_id')
        print(f"Conversation ID: {conversation_id}")
        print(f"Response: {data1.get('decision_outcome', 'No outcome')}")
        print(f"Summary: {data1.get('summary', 'No summary')[:100]}...")
    else:
        print(f"Error: {response1.status_code} - {response1.text}")
        return

    # Test 2: Continue the same conversation
    print("\n=== Test 2: Continue Conversation ===")
    response2 = requests.post(f"{base_url}/query", json={
        "conversation_id": conversation_id,
        "query": "What rules were applied?"
    })

    if response2.status_code == 200:
        data2 = response2.json()
        print(f"Same Conversation ID: {data2.get('conversation_id') == conversation_id}")
        print(f"Response: {data2.get('decision_outcome', 'No outcome')}")
        print(f"Summary: {data2.get('summary', 'No summary')[:100]}...")
    else:
        print(f"Error: {response2.status_code} - {response2.text}")

    # Test 3: Get conversation history
    print("\n=== Test 3: Get Conversation History ===")
    response3 = requests.get(f"{base_url}/conversations/{conversation_id}")

    if response3.status_code == 200:
        history = response3.json()
        print(f"History has {len(history.get('history', []))} messages")
        for msg in history.get('history', []):
            print(f"  {msg['type']}: {msg['content'][:50]}...")
    else:
        print(f"Error: {response3.status_code} - {response3.text}")

    # Test 4: List recent conversations
    print("\n=== Test 4: List Recent Conversations ===")
    response4 = requests.get(f"{base_url}/conversations")

    if response4.status_code == 200:
        conversations = response4.json()
        print(f"Found {len(conversations.get('conversations', []))} recent conversations")
        for conv in conversations.get('conversations', [])[:3]:  # Show first 3
            print(f"  ID: {conv['id'][:8]}... Title: {conv['title']}")
    else:
        print(f"Error: {response4.status_code} - {response4.text}")

    # Test 5: Educational query with context
    print("\n=== Test 5: Educational Query with Context ===")
    response5 = requests.post(f"{base_url}/query", json={
        "conversation_id": conversation_id,
        "query": "What is DIXP?"
    })

    if response5.status_code == 200:
        data5 = response5.json()
        print(f"Educational Response: {data5.get('educational_content', 'No content')[:100]}...")
    else:
        print(f"Error: {response5.status_code} - {response5.text}")

    print("\n=== All Tests Completed ===")

if __name__ == "__main__":
    print("Testing Conversational History Functionality")
    print("Make sure the DIXP server is running on http://localhost:5000")
    print()

    try:
        test_conversation_history()
    except Exception as e:
        print(f"Test failed with error: {e}")
        print("Make sure the server is running and accessible.")