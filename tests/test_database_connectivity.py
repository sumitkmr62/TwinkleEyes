from sqlalchemy import text
from twinkleeyes.database.connection import create_db_engine


def test_db_connection():

    engine = create_db_engine()
    try:
        with engine.connect() as connection:
            row = connection.execute(
                text("""SELECT @@SERVERNAME AS ServerName""")
            ).one()
            assert row.ServerName == r"LAPTOP-KMNH49L8\MSSQLSERVER02"
    finally:
        engine.dispose()
