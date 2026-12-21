import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # Locate MCP server
    server_path = Path(__file__).with_name("mcp_server.py")

    # Configure server startup
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    # Define test cases
    test_cases = [
        (
            "Invalid employee",  #test name
            "employee_leave_balance", #tool name
            {"employee_id": "E999"} #arguments
        ),
        (
            "Empty employee ID",
            "employee_leave_balance",
            {"employee_id": ""}
        ),
        (
            "No assigned assets",
            "employee_it_assets",
            {"employee_id": "E105"}
        ),
        (
            "SQL injection",
            "employee_leave_balance",
            {"employee_id": "E102' OR '1'='1"}
        ),
        (
            "Missing argument",
            "employee_leave_balance",
            {}
        ),
        (
            "Invalid tool",
            "delete_employee",
            {"employee_id": "E102"}
        )
    ]

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Execute every test case
            for test_name, tool_name, arguments in test_cases:

                print(f"\nTEST: {test_name}")

                try:
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments
                    )

                    print("MCP error:", result.isError)

                    for content in result.content:
                        print(content.text)

                except Exception as error:
                    print("Exception:", error)


if __name__ == "__main__":
    asyncio.run(main())