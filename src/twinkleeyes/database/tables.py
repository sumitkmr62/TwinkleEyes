from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy import (
    MetaData,
    Table,
    Column,
    Integer,
    String,
    NVARCHAR,
    Identity,
    Date,
    DateTime,
    PrimaryKeyConstraint,
    ForeignKeyConstraint,
    UniqueConstraint,
    CheckConstraint,
    Index,
    text,
)

metadata = MetaData(schema="master_data")
employees_table = Table(
    "Employees",
    metadata,
    Column("EmployeeKey", Integer, Identity(start=1, increment=1), nullable=False),
    Column("EmployeeID", String(20), nullable=False),
    Column("EmployeeName", NVARCHAR(150), nullable=False),
    Column("JoiningDate", Date, nullable=False),
    Column("LeavingDate", Date, nullable=True),
    Column("EmploymentStatus", String(20), nullable=False),
    PrimaryKeyConstraint("EmployeeKey", name="PK_Employees", mssql_clustered=True),
    UniqueConstraint("EmployeeID", name="UQ_EmployeeID", mssql_clustered=False),
    CheckConstraint(
        "LeavingDate is NULL or LeavingDate >= JoiningDate", "CK_Employee_DateRange"
    ),
    CheckConstraint(
        "(EmploymentStatus = 'Active' AND LeavingDate is NULL) "
        "OR (EmploymentStatus = 'Inactive' AND LeavingDate is NOT NULL)",
        name="CK_Employees_EmploymentStatus",
    ),
)

stores_table = Table(
    "Stores",
    metadata,
    Column("StoreKey", Integer, Identity(start=1, increment=1), nullable=False),
    Column("StoreID", String(20), nullable=False),
    Column("StoreName", NVARCHAR(150), nullable=False),
    Column("City", NVARCHAR(100), nullable=False),
    Column("State", NVARCHAR(100), nullable=False),
    Column("OpeningDate", Date, nullable=False),
    Column("StoreStatus", String(20), nullable=False),
    PrimaryKeyConstraint("StoreKey", name="PK_Stores", mssql_clustered=True),
    UniqueConstraint("StoreID", name="UQ_StoreID", mssql_clustered=False),
)


employee_store_assignments_table = Table(
    "EmployeeStoreAssignments",
    metadata,
    Column("AssignmentKey", Integer, Identity(start=1, increment=1), nullable=False),
    Column("EmployeeKey", Integer, nullable=False),
    Column("StoreKey", Integer, nullable=False),
    Column("EffectiveFrom", Date, nullable=False),
    Column("EffectiveTo", Date, nullable=True),
    Column(
        "RecordedAtUtc",
        DATETIME2(precision=3),
        nullable=False,
        server_default=text("SYSUTCDATETIME()"),
    ),
    PrimaryKeyConstraint(
        "AssignmentKey", name="PK_EmployeeStoreAssignments", mssql_clustered=True
    ),
    ForeignKeyConstraint(
        ["EmployeeKey"],
        ["master_data.Employees.EmployeeKey"],
        name="FK_EmployeeStoreAssignments_Employees",
    ),
    ForeignKeyConstraint(
        ["StoreKey"],
        ["master_data.Stores.StoreKey"],
        name="FK_EmployeeStoreAssignments_Stores",
    ),
    CheckConstraint(
        "EffectiveTo is NULL or EffectiveTo >= EffectiveFrom",
        name="CK_EmployeeStoreAssignments_DateRange",
    ),
    Index(
        "UX_EmployeeStoreAssignments_Current",
        "EmployeeKey",
        unique=True,
        mssql_where=text("EffectiveTo IS NULL"),
    ),
)
