from typing import Any
from datetime import date
from sqlalchemy import Connection
from twinkleeyes.database.employee_writer import _upsert_employee
from twinkleeyes.database.employee_store_assignment_writer import (
    _reconcile_employee_store_assignment,
)


def persist_employee(
    conn: Connection,
    employee_record: dict[str, Any],
    store_key: int,
    effective_from: date,
) -> tuple[int, int]:
    """Persist employee and store assignment using the caller-managed transaction."""

    employee_key = _upsert_employee(conn, employee_record)
    assignment_key = _reconcile_employee_store_assignment(
        conn, employee_key, store_key, effective_from
    )
    return employee_key, assignment_key
