from twinkleeyes.ingestion.employee_validator import (
    validate_employee_headers,
    validate_employee_record,
)


def test_validate_employee_headers_success():

    # Arrange:
    headers = [
        "Emp_Code",
        "Emp_Full_Name",
        "DOJ",
        "DOL",
        "Emp_Status",
        "Branch_Code",
    ]

    required_headers = [
        "Emp_Code",
        "Emp_Full_Name",
        "DOJ",
        "DOL",
        "Emp_Status",
        "Branch_Code",
    ]
    # Act:
    header_errors = validate_employee_headers(headers, required_headers)
    # Assert:
    assert header_errors == []


def test_validate_employee_headers_missing_required_fields():
    # Arrange:
    headers = [
        "Emp_Code",
        "Emp_Full_Name",
        "DOJ",
        "DOL",
        "Emp_Status",
    ]

    required_headers = [
        "Emp_Code",
        "Emp_Full_Name",
        "DOJ",
        "DOL",
        "Emp_Status",
        "Branch_Code",
    ]

    # Act:
    header_errors = validate_employee_headers(headers, required_headers)
    # Assert:
    assert header_errors == ["Branch_Code"]


def test_validate_employee_headers_empty_input():
    # Arrange:
    headers = []

    required_headers = [
        "Emp_Code",
        "Emp_Full_Name",
        "DOJ",
        "DOL",
        "Emp_Status",
        "Branch_Code",
    ]
    # Act:
    header_errors = validate_employee_headers(headers, required_headers)
    # Assert:
    assert header_errors == ["Header row is empty."]


def test_validate_employee_record_success():
    # Arrange:
    employee_record = {
        "Emp_Code": "E1001",
        "Emp_Full_Name": "Amit Sharma",
        "DOJ": "2023-04-10",
        "DOL": None,
        "Emp_Status": "Active",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {}


def test_validate_employee_record_missing_required_fields():
    # Arrange:
    employee_record = {
        "Emp_Full_Name": "Amit Sharma",
        "DOJ": "2023-04-10",
        "DOL": "2024-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    # Assert:
    assert validation_errors == {"Emp_Code": "missing field"}


def test_validate_employee_record_empty_required_values():
    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "",
        "DOJ": "2023-04-10",
        "DOL": "2024-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"Emp_Full_Name": "value cannot be empty"}


def test_validate_employee_record_invalid_dol_format():
    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-04-10",
        "DOL": "224-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"DOL": "invalid date"}


def test_validate_employee_record_empty_optional_dol():
    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": "",
        "Emp_Status": "Active",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    # Assert:
    assert validation_errors == {}


def test_validate_employee_record_invalid_optional_dol_format():
    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": "2023-101-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    # Assert:
    assert validation_errors == {"DOL": "invalid date"}


def test_validate_employee_record_multiple_validation_errors():
    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "",
        "DOL": "2023-101-04",
        "Emp_Status": "Inactive",
    }
    # Act:
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {
        "Emp_Full_Name": "value cannot be empty",
        "DOL": "invalid date",
        "Branch_Code": "missing field",
        "DOJ": "missing field",
    }


def test_validate_employee_record_active_without_dol():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": None,
        "Emp_Status": "Active",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {}


def test_validate_employee_record_active_with_dol():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": "2026-10-04",
        "Emp_Status": "Active",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"Emp_Status": "DOL populated for active employee"}


def test_validate_employee_record_inactive_without_dol():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": None,
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"Emp_Status": "inactive employee without DOL"}


def test_validate_employee_record_inactive_with_dol():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": "2024-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {}


def test_validate_employee_record_unsupported_employment_status():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-10-04",
        "DOL": "2024-10-04",
        "Emp_Status": "On Hold",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {
        "Emp_Status": "allowed employment status values are ('Active', 'Inactive')"
    }


def test_validate_employee_record_dol_preceds_doj():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2024-10-04",
        "DOL": "2023-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"DOL": "DOL cannot precede DOJ"}


def test_validate_employee_record_valid_branch_code():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2024-10-04",
        "DOL": "2025-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {}


def test_validate_employee_record_branch_code_with_whitespace():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2024-10-04",
        "DOL": "2025-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": " S001 ",
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {}


def test_validate_employee_record_none_branch_code():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2024-10-04",
        "DOL": "2025-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": None,
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"Branch_Code": "value cannot be empty"}


def test_validate_employee_record_integer_branch_code():
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2024-10-04",
        "DOL": "2025-10-04",
        "Emp_Status": "Inactive",
        "Branch_Code": 123,
    }
    validation_errors = validate_employee_record(employee_record)
    assert validation_errors == {"Branch_Code": "must be a string"}
