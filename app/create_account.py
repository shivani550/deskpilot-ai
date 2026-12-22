from getpass import getpass
from authentication import hash_password

employee_id = input("Employee ID: ").strip().upper()
email = input("Email: ").strip().lower()
password = getpass("Password: ")

hashed_password = hash_password(password)

print("\nEmployee ID:", employee_id)
print("Email:", email)
print("Password hash:", hashed_password)