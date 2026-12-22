import asyncio
import sys
import json
import os

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()

# Only these tools are permitted
ALLOWED_TOOLS = {
    "employee_leave_balance",
    "employee_department",
    "employee_it_assets"
}

async def call_mcp_tool(tool_name: str, employee_id: str):

    # Reject unsupported tools
    if tool_name not in ALLOWED_TOOLS:
        return {"error": "Unsupported MCP tool"}

    # Locate the MCP server
    server_path = Path(__file__).with_name("mcp_server.py")

    # Configure the server process
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)],
        env={
            "AUTHENTICATED_EMPLOYEE_ID": employee_id,
            "DB_HOST": os.environ["DB_HOST"],
            "DB_PORT": os.environ["DB_PORT"],
            "DB_NAME": os.environ["DB_NAME"],
            "DB_USER": os.environ["DB_USER"],
            "DB_PASSWORD": os.environ["DB_PASSWORD"]
        }
    )

    # Establish communication
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize the MCP connection
            await session.initialize()

            # Dynamically call the selected tool
            result = await session.call_tool(
                tool_name,
                arguments={"employee_id": employee_id}
            )

            # Handle MCP execution errors
            if result.isError:
                return {"error": "MCP tool execution failed"}

            # Convert JSON response into Python dictionary
            for content in result.content:
                if content.type == "text":
                    try:
                        data = json.loads(content.text)

                        if isinstance(data, dict):
                            return data

                    except json.JSONDecodeError:
                        continue

            return {"error": "Invalid MCP response"}


# Independent testing
async def main():

    for tool_name in ALLOWED_TOOLS:

        result = await call_mcp_tool(tool_name, "E102")

        print("\nTool:", tool_name)
        print("Result:", result)


if __name__ == "__main__":
    asyncio.run(main())