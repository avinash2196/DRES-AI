#!/usr/bin/env python3
"""
Test the API response format
"""
import requests

def test_api():
    try:
        response = requests.post('http://localhost:5000/query', json={
            'query': 'Why was record 123 rejected?'
        })
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Response structure:")
            for key, value in data.items():
                print(f"  {key}: {type(value)}")
                if isinstance(value, list):
                    print(f"    Items: {len(value)}")
                    for i, item in enumerate(value[:3]):  # Show first 3 items
                        print(f"      {i+1}. {item}")
                elif isinstance(value, str) and len(value) > 100:
                    print(f"    Preview: {value[:100]}...")
                else:
                    print(f"    Value: {value}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    test_api()