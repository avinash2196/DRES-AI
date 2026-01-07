#!/usr/bin/env python3
"""
Test MCP servers
"""
import requests

def test_dres_server():
    try:
        response = requests.post('http://localhost:3001/call_tool', json={
            'tool': 'get_rules',
            'args': {}
        })
        print(f"DRES server status: {response.status_code}")
        if response.status_code == 200:
            print("DRES server is working")
        else:
            print(f"DRES server error: {response.text}")
    except Exception as e:
        print(f"DRES server connection error: {e}")

def test_main_app():
    try:
        response = requests.post('http://localhost:5000/query', json={
            'query': 'Why was record 123 rejected?'
        })
        print(f"Main app status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Main app connection error: {e}")

if __name__ == "__main__":
    test_dres_server()
    test_main_app()