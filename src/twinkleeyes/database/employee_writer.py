from typing import Any
from sqlalchemy import Connection, Engine, insert, update, select
from twinkleeyes.database.tables import employees_table

SOURCE_OWNED_COLUMNS = (
    "EmployeeName",
    "JoiningDate",
    "LeavingDate",
    "EmploymentStatus",
)


def insert_employee(engine: Engine, employee_record: dict[str, Any]) -> int:
    """Insert a mapped employee record and return the generated EmployeeKey."""

    stmt = (
        insert(employees_table)
        .values(**employee_record)
        .returning(employees_table.c.EmployeeKey)
    )

    with engine.begin() as conn:
        result = conn.execute(stmt)
        employee_key = result.scalar_one()

    return int(employee_key)


def update_employee(engine: Engine, employee_record: dict[str, Any]) -> bool:
    """Update an existing employee's source owned columns if any value changed."""

    employee_id = employee_record["EmployeeID"]
    new_values = {col: employee_record[col] for col in SOURCE_OWNED_COLUMNS}

    select_stmt = select(
        *(employees_table.c[col] for col in SOURCE_OWNED_COLUMNS)
    ).where(employees_table.c.EmployeeID == employee_id)

    with engine.begin() as conn:
        existing_row = conn.execute(select_stmt).mappings().one_or_none()

        # Employee does not exist
        if existing_row is None:
            return False

        # Skip update when all four sourced-owned column values are identical
        if dict(existing_row) == new_values:
            return False

        update_stmt = (
            update(employees_table)
            .where(employees_table.c.EmployeeID == employee_id)
            .values(**new_values)
        )
        result = conn.execute(update_stmt)
        return result.rowcount > 0


def _upsert_employee(conn: Connection, employee_record: dict[str, Any]) -> int:
    """Upsert an employee using an existing SQLAlchemy connection."""

    employee_id = employee_record["EmployeeID"]

    select_stmt = select(
        employees_table.c.EmployeeKey,
        *(employees_table.c[col] for col in SOURCE_OWNED_COLUMNS),
    ).where(employees_table.c.EmployeeID == employee_id)

    is_existing_row = conn.execute(select_stmt).mappings().one_or_none()

    if is_existing_row is None:
        insert_stmt = (
            insert(employees_table)
            .values(**employee_record)
            .returning(employees_table.c.EmployeeKey)
        )
        inserted_employee_key = conn.execute(insert_stmt).scalar_one()
        return int(inserted_employee_key)

    # Extract existing employee key
    existing_employee_key = is_existing_row["EmployeeKey"]

    # Build new values
    new_employee_record = {col: employee_record[col] for col in SOURCE_OWNED_COLUMNS}

    # Compare existing values
    existing_employee_record = {
        col: is_existing_row[col] for col in SOURCE_OWNED_COLUMNS
    }

    if new_employee_record == existing_employee_record:
        return existing_employee_key

    # UPDATE only if changed
    update_stmt = (
        update(employees_table)
        .where(employees_table.c.EmployeeKey == existing_employee_key)
        .values(**new_employee_record)
    )

    # Return EmployeeKey
    conn.execute(update_stmt)
    return int(existing_employee_key)


def upsert_employee(engine: Engine, employee_record: dict[str, Any]) -> int:
    """Upsert employee within its own transaction."""
    with engine.begin() as conn:
        return _upsert_employee(conn, employee_record)
