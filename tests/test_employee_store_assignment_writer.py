from datetime import date, timedelta
from sqlalchemy import select, delete, func
from twinkleeyes.database.connection import create_db_engine
import pytest
from twinkleeyes.database.tables import employee_store_assignments_table
from twinkleeyes.database.employee_store_assignment_writer import (
    reconcile_employee_store_assignment,
)


@pytest.fixture(scope="module")
def db_engine():
    """Provide the SQL Server engine using Windows Authentication."""
    engine = create_db_engine()
    yield engine
    engine.dispose()


def test_reconcile_employee_store_initial_assignment(db_engine):
    emp_store_assignment_record = {
        "EmployeeKey": 1,
        "StoreKey": 1,
        "EffectiveFrom": date(2020, 1, 1),
    }
    assignment_key = None
    try:
        assignment_key = reconcile_employee_store_assignment(
            engine=db_engine,
            employee_key=emp_store_assignment_record["EmployeeKey"],
            store_key=emp_store_assignment_record["StoreKey"],
            effective_from=emp_store_assignment_record["EffectiveFrom"],
        )

        select_stmt = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == assignment_key
        )
        with db_engine.begin() as conn:
            row = conn.execute(select_stmt).mappings().one()

        assert isinstance(assignment_key, int)
        assert row["EmployeeKey"] == emp_store_assignment_record["EmployeeKey"]
        assert row["StoreKey"] == emp_store_assignment_record["StoreKey"]
        assert row["EffectiveFrom"] == emp_store_assignment_record["EffectiveFrom"]
    finally:
        if assignment_key is not None:
            cleanup_stmt = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey == assignment_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_reconcile_employee_same_store_assignment(db_engine):
    emp_store_assignment_record = {
        "EmployeeKey": 1,
        "StoreKey": 1,
        "EffectiveFrom": date(2020, 1, 1),
    }
    assignment_key_initial = None
    assignment_key_reassignment = None
    try:
        assignment_key_initial = reconcile_employee_store_assignment(
            db_engine,
            employee_key=emp_store_assignment_record["EmployeeKey"],
            store_key=emp_store_assignment_record["StoreKey"],
            effective_from=emp_store_assignment_record["EffectiveFrom"],
        )
        assignment_key_reassignment = reconcile_employee_store_assignment(
            db_engine,
            employee_key=emp_store_assignment_record["EmployeeKey"],
            store_key=emp_store_assignment_record["StoreKey"],
            effective_from=emp_store_assignment_record["EffectiveFrom"],
        )
        select_stmt_initial = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == assignment_key_initial
        )
        select_stmt_reassignment = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey
            == assignment_key_reassignment
        )
        count_current_stmt = (
            select(func.count())
            .select_from(employee_store_assignments_table)
            .where(
                employee_store_assignments_table.c.EmployeeKey
                == emp_store_assignment_record["EmployeeKey"],
                employee_store_assignments_table.c.EffectiveTo.is_(None),
            )
        )
        with db_engine.connect() as conn:
            row_initial = conn.execute(select_stmt_initial).mappings().one()
            row_reassignment = conn.execute(select_stmt_reassignment).mappings().one()
            current_assignment_count = conn.execute(count_current_stmt).scalar_one()

        assert row_initial["AssignmentKey"] == row_reassignment["AssignmentKey"]
        assert current_assignment_count == 1
    finally:
        if (
            assignment_key_initial is not None
            or assignment_key_reassignment is not None
        ):
            cleanup_stmt = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey
                == assignment_key_initial
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_reconcile_employee_different_store_assignment(db_engine):
    emp_original_record = {
        "EmployeeKey": 1,
        "StoreKey": 1,
        "EffectiveFrom": date(2020, 1, 1),
    }
    emp_transfer_record = {
        "EmployeeKey": 1,
        "StoreKey": 3,
        "EffectiveFrom": date(2020, 5, 1),
    }
    initial_assignment_key = None
    transfer_assignment_key = None

    try:
        initial_assignment_key = reconcile_employee_store_assignment(
            engine=db_engine,
            employee_key=emp_original_record["EmployeeKey"],
            store_key=emp_original_record["StoreKey"],
            effective_from=emp_original_record["EffectiveFrom"],
        )
        transfer_assignment_key = reconcile_employee_store_assignment(
            engine=db_engine,
            employee_key=emp_transfer_record["EmployeeKey"],
            store_key=emp_transfer_record["StoreKey"],
            effective_from=emp_transfer_record["EffectiveFrom"],
        )
        select_stmt = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == transfer_assignment_key
        )
        select_original_effective_to_after_update = select(
            employee_store_assignments_table
        ).where(
            employee_store_assignments_table.c.AssignmentKey == initial_assignment_key
        )

        with db_engine.connect() as conn:
            row = conn.execute(select_stmt).mappings().one()
            row_effective_to = (
                conn.execute(select_original_effective_to_after_update).mappings().one()
            )
            assert row["EffectiveTo"] is None
            assert initial_assignment_key != transfer_assignment_key
            assert row_effective_to["StoreKey"] == emp_original_record["StoreKey"]
            assert row["EmployeeKey"] == emp_transfer_record["EmployeeKey"]
            assert row["StoreKey"] == emp_transfer_record["StoreKey"]
            assert row["EffectiveFrom"] == emp_transfer_record["EffectiveFrom"]
            assert row_effective_to["EffectiveTo"] == emp_transfer_record[
                "EffectiveFrom"
            ] - timedelta(days=1)
    finally:
        if initial_assignment_key is not None or transfer_assignment_key is not None:
            cleanup_stmt_initial = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey
                == initial_assignment_key
            )
            cleanup_stmt_transfer = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey
                == transfer_assignment_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt_initial)
                conn.execute(cleanup_stmt_transfer)


def test_reconcile_employee_same_transfer_dates(db_engine):
    original_emp_record = {
        "EmployeeKey": 1,
        "StoreKey": 1,
        "EffectiveFrom": date(2020, 1, 1),
    }
    transfer_emp_record = {
        "EmployeeKey": 1,
        "StoreKey": 3,
        "EffectiveFrom": date(2020, 1, 1),
    }

    initial_assignment_key = None
    try:
        initial_assignment_key = reconcile_employee_store_assignment(
            engine=db_engine,
            employee_key=original_emp_record["EmployeeKey"],
            store_key=original_emp_record["StoreKey"],
            effective_from=original_emp_record["EffectiveFrom"],
        )
        with pytest.raises(ValueError):
            reconcile_employee_store_assignment(
                db_engine,
                employee_key=transfer_emp_record["EmployeeKey"],
                store_key=transfer_emp_record["StoreKey"],
                effective_from=transfer_emp_record["EffectiveFrom"],
            )
        select_stmt = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == initial_assignment_key
        )
        with db_engine.connect() as conn:
            row = conn.execute(select_stmt).mappings().one()

        assert row["StoreKey"] == original_emp_record["StoreKey"]
        assert row["EffectiveFrom"] == original_emp_record["EffectiveFrom"]
        assert row["EffectiveTo"] is None
    finally:
        if initial_assignment_key is not None:
            cleanup_stmt = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey
                == initial_assignment_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)


def test_reconcile_employee_earlier_transfer_date(db_engine):
    original_emp_record = {
        "EmployeeKey": 1,
        "StoreKey": 1,
        "EffectiveFrom": date(2020, 1, 1),
    }
    transfer_emp_record = {
        "EmployeeKey": 1,
        "StoreKey": 3,
        "EffectiveFrom": date(2019, 12, 31),
    }

    initial_assignment_key = None
    try:
        initial_assignment_key = reconcile_employee_store_assignment(
            engine=db_engine,
            employee_key=original_emp_record["EmployeeKey"],
            store_key=original_emp_record["StoreKey"],
            effective_from=original_emp_record["EffectiveFrom"],
        )
        with pytest.raises(ValueError):
            reconcile_employee_store_assignment(
                db_engine,
                employee_key=transfer_emp_record["EmployeeKey"],
                store_key=transfer_emp_record["StoreKey"],
                effective_from=transfer_emp_record["EffectiveFrom"],
            )
        select_stmt = select(employee_store_assignments_table).where(
            employee_store_assignments_table.c.AssignmentKey == initial_assignment_key
        )
        with db_engine.connect() as conn:
            row = conn.execute(select_stmt).mappings().one()

        assert row["StoreKey"] == original_emp_record["StoreKey"]
        assert row["EffectiveFrom"] == original_emp_record["EffectiveFrom"]
        assert row["EffectiveTo"] is None
    finally:
        if initial_assignment_key is not None:
            cleanup_stmt = delete(employee_store_assignments_table).where(
                employee_store_assignments_table.c.AssignmentKey
                == initial_assignment_key
            )
            with db_engine.begin() as conn:
                conn.execute(cleanup_stmt)
