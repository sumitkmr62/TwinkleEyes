from datetime import date, datetime
from twinkleeyes.ingestion.employee_mapper import map_employee_record


def test_map_employee_record_success():

    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-04-10",
        "DOL": None,
        "Emp_Status": "Active",
        "Branch_Code": "S001",
    }

    expected_record = {
        "EmployeeID": "E001",
        "EmployeeName": "Akash Sharma",
        "JoiningDate": date(2023, 4, 10),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }

    # Act:
    mapped_records = map_employee_record(employee_record)

    # Assert:
    assert mapped_records == expected_record


def test_map_employee_record_inactive_populated_dol():

    # Arrange:
    employee_record = {
        "Emp_Code": "E001",
        "Emp_Full_Name": "Akash Sharma",
        "DOJ": "2023-04-10",
        "DOL": "2024-04-10",
        "Emp_Status": "Inactive",
        "Branch_Code": "S001",
    }

    expected_record = {
        "EmployeeID": "E001",
        "EmployeeName": "Akash Sharma",
        "JoiningDate": date(2023, 4, 10),
        "LeavingDate": date(2024, 4, 10),
        "EmploymentStatus": "Inactive",
    }

    # Act:
    mapped_record = map_employee_record(employee_record)

    # Assert:
    assert mapped_record == expected_record
