from sqlalchemy import Connection, select

from twinkleeyes.database.tables import stores_table


def resolve_store_key(conn: Connection, store_id: str) -> int:
    select_stmt = select(stores_table.c.StoreKey).where(
        stores_table.c.StoreID == store_id
    )

    store_key = conn.execute(select_stmt).scalar_one_or_none()

    if store_key is None:
        raise ValueError(f"No store found for StoreID: {store_id}")

    return store_key
