from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)
import os
import psycopg

from dotenv import load_dotenv

load_dotenv()


# Initialize the password hashing object
password_hasher = PasswordHasher()


def hash_password(password: str) -> str:

    # Generate a secure password hash
    return password_hasher.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:

    try:

        # Verify password against the stored hash
        return password_hasher.verify(
            stored_hash,
            password
        )

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError
    ):

        return False

def get_auth_db_connection():

    # Connect using authentication-specific credentials
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("AUTH_DB_USER"),
        password=os.getenv("AUTH_DB_PASSWORD")
    )


def authenticate_employee(email: str, password: str):

    # Normalize the entered email
    email = email.strip().lower()

    # Establish database connection
    with get_auth_db_connection() as conn:

        with conn.cursor() as cursor:

            # Retrieve active employee account
            cursor.execute(
                """
                SELECT employee_id, password_hash
                FROM employee_accounts
                WHERE email = %s
                AND is_active = TRUE
                """,
                (email,)
            )

            result = cursor.fetchone()

    # Reject unknown or inactive accounts
    if result is None:
        return None

    # Unpack the returned tuple
    employee_id, stored_hash = result

    # Verify the entered password
    if not verify_password(password, stored_hash):
        return None

    # Return verified employee identity
    return employee_id

if __name__ == "__main__":

    from getpass import getpass

    email = input("Enter email: ")

    password = getpass("Enter password: ")

    employee_id = authenticate_employee(
        email,
        password
    )

    if employee_id is None:
        print("Invalid email or password.")

    else:
        print("Login successful!")
        print("Authenticated employee:", employee_id)