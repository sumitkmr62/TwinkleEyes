from datetime import date, datetime
from twinkleeyes.ingestion.employee_validator import (
    validate_employee_record,
)


def map_employee_record(
    employee_record: dict[str, str],
) -> dict[str, str | date | None]:
    """Map a raw employee record with target schema."""
    errors = validate_employee_record(employee_record)
    if errors:
        raise ValueError(f"Invalid employee record: {errors}")

    dol = employee_record.get("DOL")
    leaving_date = (
        datetime.strptime(str(dol).strip(), "%Y-%m-%d").date()
        if dol is not None and str(dol).strip() != ""
        else None
    )
    return {
        "EmployeeID": str(employee_record["Emp_Code"]).strip(),
        "EmployeeName": str(employee_record["Emp_Full_Name"]).strip(),
        "JoiningDate": datetime.strptime(
            str(employee_record["DOJ"]).strip(), "%Y-%m-%d"
        ).date(),
        "LeavingDate": leaving_date,
        "EmploymentStatus": str(employee_record["Emp_Status"]).strip(),
    }
