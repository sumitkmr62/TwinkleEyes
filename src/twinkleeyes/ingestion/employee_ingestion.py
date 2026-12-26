from datetime import date
from typing import Any

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError
from twinkleeyes.ingestion.employee_validator import validate_employee_record
from twinkleeyes.ingestion.employee_mapper import map_employee_record
from twinkleeyes.database.store_reader import resolve_store_key
from twinkleeyes.database.employee_persistance import persist_employee


def ingest_employee_records(
    engine: Engine, employee_records: list[dict[str, Any]], effective_from: date
) -> list[dict[str, Any]]:
    """Validate and persist employee records individually."""

    results: list[dict[str, Any]] = []

    # process each employee
    for employee_record in employee_records:

        employee_id = str(employee_record.get("Emp_Code", "")).strip() or None

        # validate source record
        validation_errors = validate_employee_record(employee_record)

        if validation_errors:
            results.append(
                {
                    "EmployeeID": employee_id,
                    "Status": "REJECTED",
                    "EmployeeKey": None,
                    "AssignmentKey": None,
                    "Errors": [
                        f"{field}: {message}"
                        for field, message in validation_errors.items()
                    ],
                }
            )
            continue

        # Map employee and extract store ID
        try:
            mapped_employee = map_employee_record(employee_record)
            store_id = employee_record["Branch_Code"].strip()

            # Resolve store and persist employee
            with engine.begin() as conn:
                store_key = resolve_store_key(conn, store_id)
                employee_key, assignment_key = persist_employee(
                    conn, mapped_employee, store_key, effective_from
                )
        except ValueError as exc:
            results.append(
                {
                    "EmployeeID": employee_id,
                    "Status": "REJECTED",
                    "EmployeeKey": None,
                    "AssignmentKey": None,
                    "Errors": [str(exc)],
                }
            )
            continue
        except SQLAlchemyError as exc:
            results.append(
                {
                    "EmployeeID": employee_id,
                    "Status": "FAILED",
                    "EmployeeKey": None,
                    "AssignmentKey": None,
                    "Errors": [str(exc)],
                }
            )
            continue
        # Record successful outcome
        results.append(
            {
                "EmployeeID": employee_id,
                "Status": "SUCCESS",
                "EmployeeKey": employee_key,
                "AssignmentKey": assignment_key,
                "Errors": [],
            }
        )

    return results
