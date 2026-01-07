"""
Test script to validate DIXP setup
"""

import requests
import time

def test_mcp_servers():
    print("Testing MCP servers...")
    
    # Test DRES server
    try:
        response = requests.post("http://localhost:3001/call_tool", json={
            "tool": "get_rules"
        })
        print(f"DRES server response: {response.status_code}")
    except Exception as e:
        print(f"DRES server error: {e}")
    
    # Test DB server
    try:
        response = requests.post("http://localhost:3002/call_tool", json={
            "tool": "query_db",
            "args": {"sql": "SELECT 1 as test"}
        })
        print(f"DB server response: {response.status_code}")
    except Exception as e:
        print(f"DB server error: {e}")

def test_main_app():
    print("Testing main application...")
    try:
        response = requests.post("http://localhost:5000/query", json={
            "query": "Why was record 123 rejected?"
        })
        print(f"Main app response: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Main app error: {e}")

if __name__ == "__main__":
    print("Starting DIXP validation tests...")
    time.sleep(2)  # Wait for servers to start
    test_mcp_servers()
    test_main_app()
    print("Tests completed.")