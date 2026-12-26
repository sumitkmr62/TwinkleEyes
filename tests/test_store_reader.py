from datetime import date
from unittest.mock import Mock
import pytest
from sqlalchemy import insert
from sqlalchemy.exc import MultipleResultsFound
from twinkleeyes.database.tables import stores_table
from twinkleeyes.database.connection import create_db_engine
from twinkleeyes.database.store_reader import resolve_store_key


@pytest.fixture(scope="module")
def db_engine():
    """Provide the SQL Server engine using Windows Authentication."""
    engine = create_db_engine()
    yield engine
    engine.dispose()


def test_resolve_store_key_existing_store_id(db_engine):

    # Arrange:
    store_record = {
        "StoreID": "TEST_STORE_001",
        "StoreName": "TestNoida",
        "City": "Noida",
        "State": "Uttar Pradesh",
        "OpeningDate": date(2020, 1, 1),
        "StoreStatus": "Active",
    }
    insert_stmt = (
        insert(stores_table).values(**store_record).returning(stores_table.c.StoreKey)
    )

    with db_engine.connect() as conn:
        transaction = conn.begin()

        try:
            generated_store_key = conn.execute(insert_stmt).mappings().one()
            check_store_key = resolve_store_key(conn, store_record["StoreID"])

            assert isinstance(check_store_key, int)
            assert check_store_key == generated_store_key["StoreKey"]
        finally:
            transaction.rollback()


def test_resolve_store_key_unknown_store_id(db_engine):

    unknown_store_id = "TEST_STORE_999"

    with db_engine.connect() as conn:
        with pytest.raises(
            ValueError, match="No store found for StoreID: TEST_STORE_999"
        ):
            resolve_store_key(conn, unknown_store_id)


def test_resolve_store_key_multiple_results():

    # Arrange:
    store_id = "DUPLICATE_STORE"

    mock_result = Mock()
    mock_result.scalar_one_or_none.side_effect = MultipleResultsFound("")

    mock_conn = Mock()
    mock_conn.execute.return_value = mock_result

    with pytest.raises(MultipleResultsFound):
        resolve_store_key(mock_conn, store_id)

    mock_conn.execute.assert_called_once()
    mock_result.scalar_one_or_none.assert_called_once_with()
