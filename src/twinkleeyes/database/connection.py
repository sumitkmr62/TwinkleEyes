from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine


def create_db_engine() -> Engine:
    """Create a SQLAlchemy Engine for SQL Server using windows authentication."""
    connection_url = URL.create(
        "mssql+pyodbc",
        host=r"LAPTOP-KMNH49L8\MSSQLSERVER02",
        database="TwinkleEyes",
        query={
            "driver": "ODBC Driver 18 for SQL Server",
            "Trusted_Connection": "yes",
            "TrustServerCertificate": "yes",
            "Encrypt": "yes",
        },
    )

    engine = create_engine(connection_url)
    return engine
