from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mcp_server.tools_registry import TOOLS


app = FastAPI(title="AutoOps MCP Server")


class ToolRequest(BaseModel):
    tool_name: str
    arguments: dict


@app.post("/tools/execute")
def execute_tool(req: ToolRequest):
    if req.tool_name not in TOOLS:
        raise HTTPException(status_code=404, detail="Tool not found")

    tool = TOOLS[req.tool_name]

    try:
        result = tool(**req.arguments)
        return {
            "tool": req.tool_name,
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

