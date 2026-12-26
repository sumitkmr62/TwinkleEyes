from sqlalchemy import Connection, Engine, select, insert, update
from datetime import date, timedelta
from twinkleeyes.database.tables import employee_store_assignments_table


def _reconcile_employee_store_assignment(
    conn: Connection, employee_key: int, store_key: int, effective_from: date
) -> int:
    """Reconcile an employee's current store assignment within a single transaction."""
    select_stmt = select(
        employee_store_assignments_table.c.AssignmentKey,
        employee_store_assignments_table.c.StoreKey,
        employee_store_assignments_table.c.EffectiveFrom,
    ).where(
        employee_store_assignments_table.c.EmployeeKey == employee_key,
        employee_store_assignments_table.c.EffectiveTo.is_(None),
    )
    current_assignment = conn.execute(select_stmt).mappings().one_or_none()

    # 1. No existing current assignments
    if current_assignment is None:
        insert_stmt = (
            insert(employee_store_assignments_table)
            .values(
                EmployeeKey=employee_key,
                StoreKey=store_key,
                EffectiveFrom=effective_from,
                EffectiveTo=None,
            )
            .returning(employee_store_assignments_table.c.AssignmentKey)
        )
        return int(conn.execute(insert_stmt).scalar_one())

    # 2. Existing current assignment has the same StoreKey -> no change
    if current_assignment["StoreKey"] == store_key:
        return int(current_assignment["AssignmentKey"])

    # 3. Validate transfer date before closing the existing assignment
    current_effective_from = current_assignment["EffectiveFrom"]
    if effective_from <= current_effective_from:
        raise ValueError(
            f"Transfer date {effective_from} must be after the existing "
            f"assignment's EffectiveFrom {current_effective_from}."
        )
    # 4. Existing current assignment but different StoreKey -> close previous, then insert new current row
    previous_effective_to = effective_from - timedelta(days=1)

    close_stmt = (
        update(employee_store_assignments_table)
        .where(
            employee_store_assignments_table.c.AssignmentKey
            == current_assignment["AssignmentKey"]
        )
        .values(EffectiveTo=previous_effective_to)
    )
    conn.execute(close_stmt)

    insert_stmt = (
        insert(employee_store_assignments_table)
        .values(
            EmployeeKey=employee_key,
            StoreKey=store_key,
            EffectiveFrom=effective_from,
            EffectiveTo=None,
        )
        .returning(employee_store_assignments_table.c.AssignmentKey)
    )
    return int(conn.execute(insert_stmt).scalar_one())


def reconcile_employee_store_assignment(
    engine: Engine, employee_key: int, store_key: int, effective_from: date
):
    """Reconcile employee within its own transaction."""
    with engine.begin() as conn:
        return _reconcile_employee_store_assignment(
            conn, employee_key, store_key, effective_from
        )
