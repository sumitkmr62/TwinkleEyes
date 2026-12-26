from datetime import date
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError
from twinkleeyes.ingestion.employee_ingestion import ingest_employee_records


@pytest.fixture
def employee_record():
    return {
        "Emp_Code": "E_TEST_INGEST_001",
        "Emp_Full_Name": "Aarav Sharma",
        "DOJ": "2025-12-25",
        "DOL": "",
        "Emp_Status": "Active",
        "Branch_Code": "ST001",
    }


@pytest.fixture
def effective_from():
    return date(2026, 12, 25)


def test_ingest_employee_success(employee_record, effective_from):

    engine = MagicMock()

    with (
        patch(
            "twinkleeyes.ingestion.employee_ingestion.resolve_store_key",
            return_value=10,
        ) as mock_resolve_store,
        patch(
            "twinkleeyes.ingestion.employee_ingestion.persist_employee",
            return_value=(101, 201),
        ) as mock_persist_employee,
    ):
        results = ingest_employee_records(engine, [employee_record], effective_from)

    assert results == [
        {
            "EmployeeID": employee_record["Emp_Code"],
            "Status": "SUCCESS",
            "EmployeeKey": 101,
            "AssignmentKey": 201,
            "Errors": [],
        }
    ]

    mock_conn = engine.begin.return_value.__enter__.return_value
    mock_resolve_store.assert_called_once_with(mock_conn, "ST001")
    mock_persist_employee.assert_called_once_with(
        mock_conn,
        {
            "EmployeeID": "E_TEST_INGEST_001",
            "EmployeeName": "Aarav Sharma",
            "JoiningDate": date(2025, 12, 25),
            "LeavingDate": None,
            "EmploymentStatus": "Active",
        },
        10,
        effective_from,
    )


def test_ingest_employee_rejected(employee_record, effective_from):

    employee_record["Emp_Full_Name"] = ""

    engine = MagicMock()

    with (
        patch(
            "twinkleeyes.ingestion.employee_ingestion.resolve_store_key"
        ) as mock_resolve_store,
        patch(
            "twinkleeyes.ingestion.employee_ingestion.persist_employee"
        ) as mock_persist_employee,
    ):
        results = ingest_employee_records(engine, [employee_record], effective_from)

    assert results == [
        {
            "EmployeeID": "E_TEST_INGEST_001",
            "Status": "REJECTED",
            "EmployeeKey": None,
            "AssignmentKey": None,
            "Errors": ["Emp_Full_Name: value cannot be empty"],
        }
    ]
    mock_resolve_store.assert_not_called()
    mock_persist_employee.assert_not_called()
    engine.begin.assert_not_called()


def test_ingest_employee_unknown_store(employee_record, effective_from):
    employee_record["Branch_Code"] = "ST999"
    engine = MagicMock()
    with (
        patch(
            "twinkleeyes.ingestion.employee_ingestion.resolve_store_key",
            side_effect=ValueError("No store found for StoreID: ST999"),
        ) as mock_resolve_store,
        patch(
            "twinkleeyes.ingestion.employee_ingestion.persist_employee"
        ) as mock_persist_employee,
    ):
        results = ingest_employee_records(engine, [employee_record], effective_from)

    assert results == [
        {
            "EmployeeID": employee_record["Emp_Code"],
            "Status": "REJECTED",
            "EmployeeKey": None,
            "AssignmentKey": None,
            "Errors": ["No store found for StoreID: ST999"],
        }
    ]
    mock_conn = engine.begin.return_value.__enter__.return_value
    mock_resolve_store.assert_called_once_with(mock_conn, "ST999")
    mock_persist_employee.assert_not_called()
    engine.begin.assert_called_once()


def test_ingest_employee_database_failure(employee_record, effective_from):
    employee_record["Branch_Code"] = "ST001"
    engine = MagicMock()
    with (
        patch(
            "twinkleeyes.ingestion.employee_ingestion.resolve_store_key",
            return_value=10,
        ) as mock_resolve_store,
        patch(
            "twinkleeyes.ingestion.employee_ingestion.persist_employee",
            side_effect=SQLAlchemyError("Database operation failed"),
        ) as mock_persist_employee,
    ):
        results = ingest_employee_records(engine, [employee_record], effective_from)

    assert results == [
        {
            "EmployeeID": employee_record["Emp_Code"],
            "Status": "FAILED",
            "EmployeeKey": None,
            "AssignmentKey": None,
            "Errors": ["Database operation failed"],
        }
    ]
    mock_conn = engine.begin.return_value.__enter__.return_value
    mock_resolve_store.assert_called_once_with(
        mock_conn, employee_record["Branch_Code"]
    )
    mock_persist_employee.assert_called_once_with(
        mock_conn,
        {
            "EmployeeID": "E_TEST_INGEST_001",
            "EmployeeName": "Aarav Sharma",
            "JoiningDate": date(2025, 12, 25),
            "LeavingDate": None,
            "EmploymentStatus": "Active",
        },
        10,
        effective_from,
    )
    engine.begin.assert_called_once()


def test_ingest_employee_continue_after_failure(employee_record, effective_from):
    employee_a = employee_record.copy()
    employee_b = employee_record.copy()

    employee_a["Emp_Code"] = "E_TEST_INGEST_002"
    employee_b["Emp_Code"] = "E_TEST_INGEST_003"

    engine = MagicMock()

    with (
        patch(
            "twinkleeyes.ingestion.employee_ingestion.resolve_store_key",
            return_value=10,
        ) as mock_resolve_store,
        patch(
            "twinkleeyes.ingestion.employee_ingestion.persist_employee",
            side_effect=[SQLAlchemyError("Database operation failed"), (101, 202)],
        ) as mock_persist_employee,
    ):
        results = ingest_employee_records(
            engine, [employee_a, employee_b], effective_from
        )

    assert results == [
        {
            "EmployeeID": employee_a["Emp_Code"],
            "Status": "FAILED",
            "EmployeeKey": None,
            "AssignmentKey": None,
            "Errors": ["Database operation failed"],
        },
        {
            "EmployeeID": employee_b["Emp_Code"],
            "Status": "SUCCESS",
            "EmployeeKey": 101,
            "AssignmentKey": 202,
            "Errors": [],
        },
    ]
    assert mock_resolve_store.call_count == 2
    assert mock_persist_employee.call_count == 2
    assert engine.begin.call_count == 2
