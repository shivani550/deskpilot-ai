
import os
import sys
import psycopg

from dotenv import load_dotenv
from authentication import hash_password

load_dotenv()


def seed_demo_account(reset=False):

    password = os.environ["DEMO_PASSWORD"]

    if not password.strip():
        raise ValueError("Demo password cannot be empty")

    password_hash = hash_password(password)

    conflict_action = (
        "DO UPDATE SET password_hash = EXCLUDED.password_hash"
        if reset
        else "DO NOTHING"
    )

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_ADMIN_USER"],
        password=os.environ["DB_ADMIN_PASSWORD"]
    ) as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                f"""
                INSERT INTO employee_accounts
                (employee_id, email, password_hash)
                VALUES (%s, %s, %s)
                ON CONFLICT (employee_id)
                {conflict_action}
                """,
                (
                    "E102",
                    "kimbal@nexatech.example",
                    password_hash
                )
            )

    print("Demo account initialization completed.")


if __name__ == "__main__":
    seed_demo_account(reset="--reset" in sys.argv)
