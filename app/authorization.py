import re


def is_valid_employee_id(employee_id: str) -> bool:

    # Check format: E followed by exactly three digits
    return bool(re.fullmatch(r"E[0-9]{3}", employee_id))


def is_authorized(
    authenticated_employee_id: str,
    requested_employee_id: str
) -> bool:

    # Reject invalid employee IDs
    if not is_valid_employee_id(authenticated_employee_id):
        return False

    if not is_valid_employee_id(requested_employee_id):
        return False

    # Allow employees to access only their own records
    return authenticated_employee_id == requested_employee_id


if __name__ == "__main__":

    print(is_authorized("E101", "E101"))
    print(is_authorized("E101", "E102"))
    print(is_authorized("E101", ""))
    print(is_authorized("E101", "E102' OR '1'='1"))