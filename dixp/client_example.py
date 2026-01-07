#!/usr/bin/env python3
"""
Example client-side formatting of the DIXP API response
"""
import requests

def format_explanation(explanation):
    """Format the JSON response into a readable explanation"""
    response = f"""Decision Outcome:
{explanation['decision_outcome']}

Summary:
{explanation['summary']}

Key Contributing Factors (Ranked):
"""
    for i, factor in enumerate(explanation['key_contributing_factors'], 1):
        response += f"{i}. {factor}\n"

    response += "\nSupporting Evidence:\n"
    for evidence in explanation['supporting_evidence']:
        response += f"- {evidence}\n"

    response += "\nTechnical Notes:\n"
    for note in explanation['technical_notes']:
        response += f"- {note}\n"

    return response

def test_formatted_response():
    try:
        response = requests.post('http://localhost:5000/query', json={
            'query': 'Why was record 123 rejected?'
        })

        if response.status_code == 200:
            data = response.json()
            print("=== RAW JSON RESPONSE ===")
            print(f"Status: {data.get('decision_outcome')}")
            print(f"Factors: {len(data.get('key_contributing_factors', []))}")
            print()

            print("=== FORMATTED EXPLANATION ===")
            formatted = format_explanation(data)
            print(formatted)
        else:
            print(f"Error: {response.text}")

    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    test_formatted_response()