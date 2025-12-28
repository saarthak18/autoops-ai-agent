import requests

MCP_URL = "http://localhost:3334/tools/execute"


def call_tool(tool_name: str, arguments: dict):
    response = requests.post(
        MCP_URL,
        json={
            "tool_name": tool_name,
            "arguments": arguments
        },
        timeout=10
    )
    response.raise_for_status()
    return response.json()["result"]
