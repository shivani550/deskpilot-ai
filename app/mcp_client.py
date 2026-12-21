import asyncio
import sys

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # Locate our MCP server file
    server_path = Path(__file__).with_name("mcp_server.py")

    # Configure how the server should start
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    # Establish communication with the server
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            # Discover available tools
            tools = await session.list_tools()

            print("Available MCP tools:")

            for tool in tools.tools:
                print(tool.name)
                print(tool.description)
                print(tool.inputSchema)
            
            print("\nCalling Leave Balance Tool:")

            result = await session.call_tool(
                "employee_leave_balance",
                arguments={"employee_id": "E102"}
            )

            print(result.content[0].text)

            print("\nCalling Department Tool:")

            result = await session.call_tool(
                "employee_department",
                arguments={"employee_id": "E103"}
            )

            print(result.content[0].text)


            print("\nCalling IT Assets Tool:")

            result = await session.call_tool(
                "employee_it_assets",
                arguments={"employee_id": "E101"}
            )

            print(result.content[0].text)

            # Test authorized leave balance
            result = await session.call_tool(
                "employee_leave_balance",
                arguments={"employee_id": "E102"}
            )
            print(result.content[0].text)

            # Test authorized department
            result = await session.call_tool(
                "employee_department",
                arguments={"employee_id": "E102"}
            )
            print(result.content[0].text)

            # Test authorized IT assets
            result = await session.call_tool(
                "employee_it_assets",
                arguments={"employee_id": "E102"}
            )
            print(result.content[0].text)
if __name__ == "__main__":
    asyncio.run(main())