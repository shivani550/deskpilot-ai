from database import get_db_connection

with get_db_connection() as conn:
    with conn.cursor() as cursor:

        # Check which database user is connected
        cursor.execute("SELECT current_user;")
        print("Connected user:", cursor.fetchone()[0])

        # Check permissions without modifying any data
        for table in ["employees", "leave_balances", "it_assets"]:

            print(f"\nTable: {table}")

            for permission in ["SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE"]:

                cursor.execute(
                    "SELECT has_table_privilege(%s, %s);",
                    (f"public.{table}", permission)
                )

                allowed = cursor.fetchone()[0]

                print(f"{permission}: {allowed}")