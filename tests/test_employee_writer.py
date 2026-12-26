import pytest
from datetime import date
from sqlalchemy import delete, select
from twinkleeyes.database.connection import create_db_engine
from twinkleeyes.database.employee_writer import (
    insert_employee,
    update_employee,
    upsert_employee,
)
from twinkleeyes.database.tables import employees_table


@pytest.fixture(scope="module")
def db_engine():
    """Provide the SQL Server engine using Windows Authentication."""
    engine = create_db_engine()
    yield engine
    engine.dispose()


def test_insert_employee_success(db_engine):
    # Arrange:
    employee_record = {
        "EmployeeID": "E_TEST_004",
        "EmployeeName": "Vikas Sharma",
        "JoiningDate": date(2023, 4, 10),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }

    employee_key = None
    try:
        # Act 1: insert and capture generated EmployeeKey
        employee_key = insert_employee(db_engine, employee_record)

        # Act 2: query SQL Server back using captured employee_key
        stmt = select(employees_table).where(
            employees_table.c.EmployeeKey == employee_key
        )

        with db_engine.connect() as conn:
            row = conn.execute(stmt).mappings().one()

        # Assert: verify persisted values
        assert isinstance(employee_key, int)
        assert row["EmployeeKey"] == employee_key
        assert row["EmployeeID"] == employee_record["EmployeeID"]
        assert row["EmployeeName"] == employee_record["EmployeeName"]
        assert row["JoiningDate"] == employee_record["JoiningDate"]
        assert row["LeavingDate"] == employee_record["LeavingDate"]
        assert row["EmploymentStatus"] == employee_record["EmploymentStatus"]

    finally:
        if employee_key is not None:
            cleanup_stmt = delete(employees_table).where(
                employees_table.c.EmployeeKey == employee_key
            )
            with db_engine.begin() as conn:
                result = conn.execute(cleanup_stmt)
                assert result.rowcount == 1


def test_update_employee_success(db_engine):
    # Arrange:
    initial_employee = {
        "EmployeeID": "E_TEST_004",
        "EmployeeName": "Employee for Update Test",
        "JoiningDate": date(2023, 4, 10),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }
    employee_key = None
    try:
        # Act 1: insert the initial employee record and capture employee key
        employee_key = insert_employee(db_engine, initial_employee)

        # Act 2: change name, set a LeavingDate and update EmploymentStatus
        updated_employee = {
            "EmployeeID": initial_employee["EmployeeID"],
            "EmployeeName": "EmployeeT for update Test",
            "JoiningDate": date(2023, 4, 10),
            "LeavingDate": date(2024, 5, 1),
            "EmploymentStatus": "Inactive",
        }
        # Act 3: call update_employee()
        was_updated = update_employee(db_engine, updated_employee)

        # Act 4: verify its true
        assert was_updated is True

        # Act 5: retrieve the employee and verify the updated values
        stmt = select(employees_table).where(
            employees_table.c.EmployeeID == initial_employee["EmployeeID"]
        )
        with db_engine.connect() as conn:
            row = conn.execute(stmt).mappings().one()

        assert row["EmployeeID"] == initial_employee["EmployeeID"]
        assert row["EmployeeName"] == "EmployeeT for update Test"
        assert row["JoiningDate"] == date(2023, 4, 10)
        assert row["LeavingDate"] == date(2024, 5, 1)
        assert row["EmploymentStatus"] == "Inactive"

        # Act 6: verify employee key not changed
        assert row["EmployeeKey"] == employee_key

    finally:
        # clean up the inserted record
        if employee_key is not None:
            cleanup_stmt = delete(employees_table).where(
                employees_table.c.EmployeeKey == employee_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_upsert_employee_insert(db_engine):

    # Arrange:
    employee_record = {
        "EmployeeID": "E_TEST_005",
        "EmployeeName": "John Doe",
        "JoiningDate": date(2025, 4, 1),
        "LeavingDate": None,
        "EmploymentStatus": "Active",
    }
    inserted_new_employee_key = upsert_employee(db_engine, employee_record)

    try:
        assert isinstance(inserted_new_employee_key, int)
        assert inserted_new_employee_key > 0

        stmt = select(employees_table).where(
            employees_table.c.EmployeeKey == inserted_new_employee_key
        )

        with db_engine.connect() as conn:
            row = conn.execute(stmt).mappings().one()

            assert row["EmployeeID"] == employee_record["EmployeeID"]
            assert row["EmployeeName"] == employee_record["EmployeeName"]
            assert row["JoiningDate"] == employee_record["JoiningDate"]
            assert row["LeavingDate"] == employee_record["LeavingDate"]
            assert row["EmploymentStatus"] == employee_record["EmploymentStatus"]

    finally:
        if inserted_new_employee_key is not None:
            cleanup_stmt = delete(employees_table).where(
                employees_table.c.EmployeeKey == inserted_new_employee_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_upsert_employee_update(db_engine):
    employee_key = None
    updated_employee = None
    try:
        employee_record = {
            "EmployeeID": "E_TEST_005",
            "EmployeeName": "John King",
            "JoiningDate": date(2022, 1, 1),
            "LeavingDate": None,
            "EmploymentStatus": "Active",
        }
        employee_key = insert_employee(db_engine, employee_record)

        employee_record_for_update = {
            "EmployeeID": "E_TEST_005",
            "EmployeeName": "John King 1",
            "JoiningDate": date(2022, 1, 1),
            "LeavingDate": date(2023, 1, 1),
            "EmploymentStatus": "Inactive",
        }
        updated_employee = upsert_employee(db_engine, employee_record_for_update)

        stmt = select(employees_table).where(
            employees_table.c.EmployeeKey == updated_employee
        )
        with db_engine.connect() as conn:
            row = conn.execute(stmt).mappings().one()

        assert row["EmployeeKey"] == updated_employee
        assert row["EmployeeID"] == employee_record_for_update["EmployeeID"]
        assert row["EmployeeName"] == employee_record_for_update["EmployeeName"]
        assert row["JoiningDate"] == employee_record_for_update["JoiningDate"]
        assert row["LeavingDate"] == employee_record_for_update["LeavingDate"]
        assert row["EmploymentStatus"] == employee_record_for_update["EmploymentStatus"]

    finally:
        if employee_key is not None:
            cleanup_stmt = delete(employees_table).where(
                employees_table.c.EmployeeKey == employee_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_upsert_employee_unchanged(db_engine):
    employee_key = None
    updated_employee = None
    try:

        employee_record = {
            "EmployeeID": "E_TEST_005",
            "EmployeeName": "John King",
            "JoiningDate": date(2022, 1, 1),
            "LeavingDate": None,
            "EmploymentStatus": "Active",
        }
        employee_key = insert_employee(db_engine, employee_record)
        employee_record_for_update = {
            "EmployeeID": "E_TEST_005",
            "EmployeeName": "John King",
            "JoiningDate": date(2022, 1, 1),
            "LeavingDate": None,
            "EmploymentStatus": "Active",
        }
        updated_employee = upsert_employee(db_engine, employee_record_for_update)
        stmt = select(employees_table).where(
            employees_table.c.EmployeeKey == updated_employee
        )
        with db_engine.connect() as conn:
            row = conn.execute(stmt).mappings().one()

        assert updated_employee == employee_key
        assert row["EmployeeID"] == employee_record_for_update["EmployeeID"]
        assert row["EmployeeName"] == employee_record_for_update["EmployeeName"]
        assert row["JoiningDate"] == employee_record_for_update["JoiningDate"]
        assert row["LeavingDate"] == employee_record_for_update["LeavingDate"]
        assert row["EmploymentStatus"] == employee_record_for_update["EmploymentStatus"]
    finally:
        if employee_key is not None:
            cleanup_stmt = delete(employees_table).where(
                employees_table.c.EmployeeKey == employee_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)
