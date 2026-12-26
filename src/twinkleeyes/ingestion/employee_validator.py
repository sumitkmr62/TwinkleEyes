from datetime import datetime


def validate_employee_headers(
    headers: list[str], required_headers: list[str]
) -> list[str]:
    """Returns validation errors for missing or empty employee headers."""
    if not headers:
        return ["Header row is empty."]

    missing_headers = [header for header in required_headers if header not in headers]
    return missing_headers


def validate_employee_record(employee_record) -> dict[str, str]:
    """Returns validation errors for invalid employee record."""
    required_fields = {"Emp_Code", "Emp_Full_Name", "DOJ", "Emp_Status", "Branch_Code"}
    optional_fields = {"DOL"}
    date_fields = {"DOJ", "DOL"}
    allowed_employment_status = ("Active", "Inactive")
    invalid_record = {}

    # 1. check for missing required fields
    for field in required_fields:
        if field not in employee_record:
            invalid_record[field] = "missing field"

    # 2. check existing keys for empty values and date fields
    for col, value in employee_record.items():

        if col not in optional_fields:
            if value is None or str(value).strip() == "":
                invalid_record[col] = "value cannot be empty"
                continue

        if col == "Branch_Code" and not isinstance(value, str):
            invalid_record[col] = "must be a string"
            continue

        if col in date_fields:
            if value is not None and str(value).strip() != "":
                try:
                    datetime.strptime(str(value), "%Y-%m-%d")
                except ValueError:
                    invalid_record[col] = "invalid date"

        # 3. check for allowed employment status values
        if col == "Emp_Status":
            status = str(value).strip()
            if status not in allowed_employment_status:
                invalid_record[col] = (
                    f"allowed employment status values are {allowed_employment_status}"
                )

    # 4. validate employment status and DOL consistency
    status = str(employee_record.get("Emp_Status", "")).strip()
    dol = employee_record.get("DOL")
    doj = employee_record.get("DOJ")

    if status in allowed_employment_status:
        if status == "Active" and (dol is not None and str(dol).strip() != ""):
            invalid_record["Emp_Status"] = "DOL populated for active employee"
        elif status == "Inactive" and (dol is None or str(dol).strip() == ""):
            invalid_record["Emp_Status"] = "inactive employee without DOL"

    if (
        "DOJ" not in invalid_record
        and "DOL" not in invalid_record
        and dol is not None
        and doj is not None
        and str(dol).strip() != ""
        and str(doj).strip() != ""
    ):
        dol_date = datetime.strptime(str(dol).strip(), "%Y-%m-%d")
        doj_date = datetime.strptime(str(doj).strip(), "%Y-%m-%d")
        if dol_date < doj_date:
            invalid_record["DOL"] = "DOL cannot precede DOJ"

    return invalid_record
