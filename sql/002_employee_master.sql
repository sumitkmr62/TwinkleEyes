
/*==============================================================
  Project    : TwinkleEyes
  Work Item  : CWI-004
  Purpose    : Establish Employee Master and Store Assignment
               History
  Database   : TwinkleEyes
==============================================================*/

USE [TwinkleEyes];
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;
GO

/*==============================================================
  1. EMPLOYEES MASTER TABLE
==============================================================*/

BEGIN TRY
    BEGIN TRANSACTION;

    IF OBJECT_ID(N'master_data.Employees', N'U') IS NULL
    BEGIN
        CREATE TABLE [master_data].[Employees]
        (
            EmployeeKey INT IDENTITY(1,1) NOT NULL,
            EmployeeID VARCHAR(20) NOT NULL,
            EmployeeName NVARCHAR(150) NOT NULL,
            JoiningDate DATE NOT NULL,
            LeavingDate DATE NULL,
            EmploymentStatus VARCHAR(20) NOT NULL,

            CONSTRAINT PK_Employees
                PRIMARY KEY CLUSTERED (EmployeeKey),

            CONSTRAINT UQ_EmployeeID
                UNIQUE NONCLUSTERED (EmployeeID),

            CONSTRAINT CK_Employee_DateRange
                CHECK
                (
                    LeavingDate IS NULL
                    OR LeavingDate >= JoiningDate
                ),

            CONSTRAINT CK_Employees_EmploymentStatus
                CHECK
                (
                    (EmploymentStatus = 'Active'
                     AND LeavingDate IS NULL)
                    OR
                    (EmploymentStatus = 'Inactive'
                     AND LeavingDate IS NOT NULL)
                )
        );
    END;

    /* Remove obsolete employee-store relationship. */

    IF EXISTS
    (
        SELECT 1
        FROM sys.foreign_keys
        WHERE name = N'FK_Employees_Stores'
          AND parent_object_id =
              OBJECT_ID(N'master_data.Employees')
    )
    BEGIN
        ALTER TABLE [master_data].[Employees]
        DROP CONSTRAINT [FK_Employees_Stores];
    END;

    IF COL_LENGTH(N'master_data.Employees', N'StoreKey') IS NOT NULL
    BEGIN
        ALTER TABLE [master_data].[Employees]
        DROP COLUMN [StoreKey];
    END;

    /* Add employment status constraint if missing. */

    IF NOT EXISTS
    (
        SELECT 1
        FROM sys.check_constraints
        WHERE name = N'CK_Employees_EmploymentStatus'
          AND parent_object_id =
              OBJECT_ID(N'master_data.Employees')
    )
    BEGIN
        ALTER TABLE [master_data].[Employees]
        WITH CHECK
        ADD CONSTRAINT [CK_Employees_EmploymentStatus]
        CHECK
        (
            (EmploymentStatus = 'Active'
             AND LeavingDate IS NULL)
            OR
            (EmploymentStatus = 'Inactive'
             AND LeavingDate IS NOT NULL)
        );
    END;

    /* Validate expected employee structure. */

    IF COL_LENGTH(N'master_data.Employees', N'EmployeeKey') IS NULL
       OR COL_LENGTH(N'master_data.Employees', N'EmployeeID') IS NULL
       OR COL_LENGTH(N'master_data.Employees', N'EmployeeName') IS NULL
       OR COL_LENGTH(N'master_data.Employees', N'JoiningDate') IS NULL
       OR COL_LENGTH(N'master_data.Employees', N'LeavingDate') IS NULL
       OR COL_LENGTH(N'master_data.Employees', N'EmploymentStatus') IS NULL
    BEGIN
        ;THROW 50001,
            'Employees table does not match the expected structure.', 1;
    END;

    IF COL_LENGTH(N'master_data.Employees', N'StoreKey') IS NOT NULL
    BEGIN
        ;THROW 50002,
            'Obsolete StoreKey column still exists in Employees.', 1;
    END;

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO

/*==============================================================
  2. EMPLOYEE STORE ASSIGNMENTS TABLE
==============================================================*/

BEGIN TRY
    BEGIN TRANSACTION;

    IF OBJECT_ID(
        N'master_data.EmployeeStoreAssignments',
        N'U'
    ) IS NULL
    BEGIN
        CREATE TABLE [master_data].[EmployeeStoreAssignments]
        (
            AssignmentKey INT IDENTITY(1,1) NOT NULL,
            EmployeeKey INT NOT NULL,
            StoreKey INT NOT NULL,
            EffectiveFrom DATE NOT NULL,
            EffectiveTo DATE NULL,

            RecordedAtUtc DATETIME2(3) NOT NULL
                CONSTRAINT DF_EmployeeStoreAssignment_RecordedAtUtc
                DEFAULT SYSUTCDATETIME(),

            CONSTRAINT PK_EmployeeStoreAssignments
                PRIMARY KEY CLUSTERED (AssignmentKey),

            CONSTRAINT CK_EmployeeStoreAssignments_DateRange
                CHECK
                (
                    EffectiveTo IS NULL
                    OR EffectiveTo >= EffectiveFrom
                ),

            CONSTRAINT FK_EmployeeStoreAssignments_Employees
                FOREIGN KEY (EmployeeKey)
                REFERENCES [master_data].[Employees] (EmployeeKey),

            CONSTRAINT FK_EmployeeStoreAssignments_Stores
                FOREIGN KEY (StoreKey)
                REFERENCES [master_data].[Stores] (StoreKey)
        );
    END;

    /* Validate expected assignment structure. */

    IF COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'AssignmentKey') IS NULL
    OR COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'EmployeeKey') IS NULL
    OR COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'StoreKey') IS NULL
    OR COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'EffectiveFrom') IS NULL
    OR COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'EffectiveTo') IS NULL
    OR COL_LENGTH(N'master_data.EmployeeStoreAssignments',N'RecordedAtUtc') IS NULL
    BEGIN
        ;THROW 50003,
            'EmployeeStoreAssignments table does not match the expected structure.', 1;
    END;

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO

/*==============================================================
  3. CURRENT ASSIGNMENT UNIQUE INDEX
==============================================================*/
DECLARE @CurrentIndexExists BIT = 0;
DECLARE @CurrentIndexIsValid BIT = 0;

SELECT
    @CurrentIndexExists = 1,
    @CurrentIndexIsValid =
    CASE
        WHEN i.is_unique = 1
        AND i.has_filter = 1
        AND i.is_disabled = 0
        AND c.name = N'EmployeeKey'
        AND REPLACE(i.filter_definition, ' ', '') = N'([EffectiveTo]ISNULL)'
        AND NOT EXISTS(
            SELECT 1
            FROM sys.index_columns ic2
            WHERE ic2.object_id = i.object_id
            AND ic2.index_id = i.index_id
            AND ic2.key_ordinal > 1
        )
        THEN 1
        ELSE 0
    END
FROM sys.indexes i
INNER JOIN sys.index_columns ic
    ON i.object_id = ic.object_id
    AND i.index_id = ic.index_id
    AND ic.key_ordinal = 1
INNER JOIN sys.columns c
    ON ic.object_id = c.object_id
    AND ic.column_id = c.column_id
WHERE i.object_id = OBJECT_ID(N'master_data.EmployeeStoreAssignments')
    AND i.name = N'UX_EmployeeStoreAssignments_Current';

IF @CurrentIndexExists = 1 AND @CurrentIndexIsValid = 0
BEGIN
    ;THROW 50004,
        'Current assignment index exists but has an incorrect definition.', 1;
END;

IF @CurrentIndexExists = 0
BEGIN
    CREATE UNIQUE NONCLUSTERED INDEX
        UX_EmployeeStoreAssignments_Current
    ON [master_data].[EmployeeStoreAssignments] (EmployeeKey)
    WHERE EffectiveTo IS NULL;
END;
GO

/*==============================================================
  4. FINAL SCHEMA VERIFICATION
==============================================================*/

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    c.name AS ColumnName,
    TYPE_NAME(c.user_type_id) AS DataType,
    c.is_nullable AS IsNullable
FROM sys.tables t
INNER JOIN sys.schemas s
    ON t.schema_id = s.schema_id
INNER JOIN sys.columns c
    ON t.object_id = c.object_id
WHERE s.name = N'master_data'
  AND t.name IN
  (
      N'Employees',
      N'EmployeeStoreAssignments'
  )
ORDER BY
    t.name,
    c.column_id;

SELECT
    cc.name AS ConstraintName,
    cc.definition AS ConstraintDefinition,
    cc.is_disabled AS IsDisabled
FROM sys.check_constraints cc
WHERE cc.parent_object_id =
    OBJECT_ID(N'master_data.Employees');

SELECT
    i.name AS IndexName,
    i.is_unique AS IsUnique,
    i.has_filter AS HasFilter,
    i.filter_definition AS FilterDefinition
FROM sys.indexes i
WHERE i.object_id =
    OBJECT_ID(N'master_data.EmployeeStoreAssignments');

PRINT 'CWI-004 Employee Master Data Model deployment completed.';
GO
