#!/usr/bin/env python3
"""
Test script to verify debug mode is working in running servers
"""
import requests
import time

def test_dres_server():
    try:
        # Make a test request to DRES server
        response = requests.post('http://localhost:3001/call_tool', json={
            'tool': 'get_rules',
            'args': {}
        })
        print(f"DRES server response: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"DRES server error: {e}")
        return False

def test_db_server():
    try:
        # Make a test request to DB server (this will fail due to no real DB, but should get a response)
        response = requests.post('http://localhost:3002/call_tool', json={
            'tool': 'query_db',
            'args': {'sql': 'SELECT 1', 'params': []}
        })
        print(f"DB server response: {response.status_code}")
        return True  # We expect some response, even if it's an error
    except Exception as e:
        print(f"DB server error: {e}")
        return False

def test_main_app():
    try:
        # Make a test request to main app
        response = requests.post('http://localhost:5000/query', json={
            'query': 'test query'
        })
        print(f"Main app response: {response.status_code}")
        return True
    except Exception as e:
        print(f"Main app error: {e}")
        return False

if __name__ == "__main__":
    print("Testing if servers are running and responding...")

    dres_ok = test_dres_server()
    db_ok = test_db_server()
    app_ok = test_main_app()

    print(f"\nResults:")
    print(f"DRES Server: {'OK' if dres_ok else 'NOT RESPONDING'}")
    print(f"DB Server: {'OK' if db_ok else 'NOT RESPONDING'}")
    print(f"Main App: {'OK' if app_ok else 'NOT RESPONDING'}")

    print("\nCheck the server windows for debug logging output!")