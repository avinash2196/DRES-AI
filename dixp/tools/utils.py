"""
Utility functions for DIXP
"""

def format_response(explanation: dict) -> str:
    """Format the final explanation into the required response format."""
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