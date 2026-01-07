"""
MCP Client for calling MCP server tools
"""

import requests
from typing import Dict, Any, List

class MCPClient:
    def __init__(self, server_url: str):
        self.server_url = server_url

    def call_tool(self, tool_name: str, **kwargs) -> Any:
        payload = {
            "tool": tool_name,
            "args": kwargs
        }
        response = requests.post(f"{self.server_url}/call_tool", json=payload)
        return response.json()

class MCPDRESClient:
    def __init__(self, mcp_client: MCPClient):
        self.mcp_client = mcp_client

    def evaluate_record(self, record_id: str = None, payload: Dict[str, Any] = None):
        return self.mcp_client.call_tool("evaluate_record", record_id=record_id, payload=payload)

    def get_record(self, record_id: str):
        return self.mcp_client.call_tool("get_record", record_id=record_id)

    def get_rules(self):
        return self.mcp_client.call_tool("get_rules")

class MCPDatabaseClient:
    def __init__(self, mcp_client: MCPClient):
        self.mcp_client = mcp_client

    def query_db(self, sql: str, params: List[Any] = None):
        return self.mcp_client.call_tool("query_db", sql=sql, params=params)