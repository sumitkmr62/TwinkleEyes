from datetime import date
import pytest
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError

from twinkleeyes.database.tables import (
    employees_table,
    employee_store_assignments_table,
)
from twinkleeyes.database.connection import create_db_engine
from twinkleeyes.database.employee_persistance import persist_employee


@pytest.fixture(scope="module")
def db_engine():
    """Provide the SQL server engine with Windows Authentication."""
    engine = create_db_engine()
    yield engine
    engine.dispose()


def test_successful_persistance(db_engine):
    employee_record = {
        "EmployeeID": "E_TEST_004",
        "EmployeeName": "Test_Emp_Name",
        "JoiningDate": date(2020, 1, 1),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }
    store_key = 3
    effective_from = date(2020, 5, 1)

    employee_key = None
    assignment_key = None

    try:
        with db_engine.begin() as conn:
            employee_key, assignment_key = persist_employee(
                conn=conn,
                employee_record=employee_record,
                store_key=store_key,
                effective_from=effective_from,
            )

        emp_stmt = select(employees_table).where(
            employees_table.c.EmployeeKey == employee_key
        )
        assign_stmt = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == assignment_key
        )

        with db_engine.begin() as conn:
            emp_row = conn.execute(emp_stmt).mappings().one()
            assign_row = conn.execute(assign_stmt).mappings().one()

        assert isinstance(employee_key, int)
        assert isinstance(assignment_key, int)

        # Verify employee row
        assert emp_row["EmployeeID"] == employee_record["EmployeeID"]
        assert emp_row["EmployeeName"] == employee_record["EmployeeName"]
        assert emp_row["JoiningDate"] == employee_record["JoiningDate"]
        assert emp_row["LeavingDate"] is None
        assert emp_row["EmploymentStatus"] == employee_record["EmploymentStatus"]

        # verify assignment row
        assert assign_row["EmployeeKey"] == employee_key
        assert assign_row["StoreKey"] == store_key
        assert assign_row["EffectiveFrom"] == effective_from
        assert assign_row["EffectiveTo"] is None

    finally:
        if employee_key is not None:
            cleanup_assignment = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey == assignment_key
            )

            cleanup_employee = delete(employees_table).where(
                employees_table.c.EmployeeKey == employee_key
            )

            with db_engine.begin() as conn:
                conn.execute(cleanup_assignment)
                conn.execute(cleanup_employee)


def test_persist_employee_rolls_back_on_invalid_store_key(db_engine):
    # Arrange: valid new employee but a store key that doesn't exist in master_data
    employee_record = {
        "EmployeeID": "E_TEST_ROLLBACK",
        "EmployeeName": "Rollback Test Employee",
        "JoiningDate": date(2020, 1, 1),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }
    invalid_store_key = 999999
    effective_from = date(2020, 5, 1)
    try:
        # Act & Assert 1 : FK violation raises IntegrityError
        with pytest.raises(IntegrityError):
            with db_engine.begin() as conn:
                persist_employee(
                    conn=conn,
                    employee_record=employee_record,
                    store_key=invalid_store_key,
                    effective_from=effective_from,
                )

        # Act & Assert 2: employee insert was rolled back and does not exist in SQL Server
        select_stmt = select(employees_table).where(
            employees_table.c.EmployeeID == employee_record["EmployeeID"]
        )
        with db_engine.begin() as conn:
            row = conn.execute(select_stmt).one_or_none()
        assert row is None

    finally:
        # only needed if atomicity ever break and row leaks
        cleanup_stmt = delete(employees_table).where(
            employees_table.c.EmployeeID == employee_record["EmployeeID"]
        )
        with db_engine.begin() as conn:
            conn.execute(cleanup_stmt)
