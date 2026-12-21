from database import get_db_connection


def get_leave_balance(employee_id):  #employee id as input accept krna

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT employee_id,
                       total_leaves,
                       used_leaves,
                       total_leaves - used_leaves AS remaining_leaves
                FROM leave_balances
                WHERE employee_id = %s
            """, (employee_id,))

            result = cursor.fetchone()

            if result is None: #missing record handle krna 
                return {"error": "Leave record not found"}

            return {
                "employee_id": result[0],
                "total_leaves": result[1],
                "used_leaves": result[2],
                "remaining_leaves": result[3]
            }

def get_employee_department(employee_id):

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT employee_id, name, department
                FROM employees
                WHERE employee_id = %s
            """, (employee_id,))

            result = cursor.fetchone()

            if result is None:
                return {"error": "Employee not found"}

            return {
                "employee_id": result[0],
                "name": result[1],
                "department": result[2]
            }

def get_assigned_it_assets(employee_id):

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT asset_id, asset_type, asset_name
                FROM it_assets
                WHERE employee_id = %s
            """, (employee_id,))

            results = cursor.fetchall()

            if not results:
                return {"message": "No assigned assets found"}

            return {
                "employee_id": employee_id,
                "assets": [
                    {
                        "asset_id": row[0],
                        "asset_type": row[1],
                        "asset_name": row[2]
                    }
                    for row in results
                ]
            }


if __name__ == "__main__":

    print("Leave Balance:")
    print(get_leave_balance("E102"))

    print("\nEmployee Department:")
    print(get_employee_department("E103"))

    print("\nAssigned IT Assets:")
    print(get_assigned_it_assets("E101"))

    print("\nInvalid Employee:")
    print(get_leave_balance("E999"))

    print("\nNo Assigned Assets:")
    print(get_assigned_it_assets("E105"))

    print("\nSQL Injection Test:")
    print(get_leave_balance("E102' OR '1'='1"))