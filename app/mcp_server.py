import os

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from authorization import is_authorized

from employee_queries import (
    get_leave_balance,
    get_employee_department,
    get_assigned_it_assets
)

load_dotenv()

# Trusted identity for our local prototype
AUTHENTICATED_EMPLOYEE_ID = os.getenv(
    "AUTHENTICATED_EMPLOYEE_ID", ""
)

mcp = FastMCP("DeskPilot AI")


@mcp.tool()
def employee_leave_balance(employee_id: str) -> dict:
    """Retrieve total, used and remaining leaves for an employee."""

    # Verify authorization before accessing database
    if not is_authorized(AUTHENTICATED_EMPLOYEE_ID, employee_id):
        return {"error": "Access denied"}

    return get_leave_balance(employee_id)


@mcp.tool()
def employee_department(employee_id: str) -> dict:
    """Retrieve the name and department of an employee."""

    if not is_authorized(AUTHENTICATED_EMPLOYEE_ID, employee_id):
        return {"error": "Access denied"}

    return get_employee_department(employee_id)


@mcp.tool()
def employee_it_assets(employee_id: str) -> dict:
    """Retrieve IT equipment assigned to an employee."""

    if not is_authorized(AUTHENTICATED_EMPLOYEE_ID, employee_id):
        return {"error": "Access denied"}

    return get_assigned_it_assets(employee_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
    