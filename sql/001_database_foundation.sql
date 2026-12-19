/*==============================================================
  Project    : TwinkleEyes
  Work Item  : CWI-003
  Purpose    : Establish SQL Server database foundation
  Database   : TwinkleEyes
==============================================================*/

/*==============================================================
  1. DATABASE CREATION
==============================================================*/
USE [master];
GO

IF DB_ID(N'TwinkleEyes') IS NULL
BEGIN
	EXEC(N'CREATE DATABASE [TwinkleEyes]');
END;
GO

/*==============================================================
  2. DATABASE CONFIGURATION
==============================================================*/

ALTER DATABASE [TwinkleEyes]
SET RECOVERY SIMPLE;
GO

USE [TwinkleEyes];
GO

/*==============================================================
  3. SCHEMA CREATION
==============================================================*/

IF SCHEMA_ID(N'master_data') IS NULL
	EXEC(N'CREATE SCHEMA [master_data] AUTHORIZATION dbo');
GO

IF SCHEMA_ID(N'sales') IS NULL
	EXEC(N'CREATE SCHEMA [sales] AUTHORIZATION dbo');
GO

IF SCHEMA_ID(N'workforce') IS NULL
	EXEC(N'CREATE SCHEMA [workforce] AUTHORIZATION dbo');
GO

IF SCHEMA_ID(N'incentives') IS NULL
	EXEC(N'CREATE SCHEMA [incentives] AUTHORIZATION dbo');
GO

/*==============================================================
  4. STORES MASTER TABLE
==============================================================*/

IF OBJECT_ID(N'[master_data].[Stores]', N'U') IS NULL
BEGIN
	CREATE TABLE [master_data].[Stores](
		StoreKey INT IDENTITY(1,1) NOT NULL,
		StoreID VARCHAR(20) NOT NULL,
		StoreName NVARCHAR(150) NOT NULL,
		City NVARCHAR(100) NOT NULL,
		State NVARCHAR(100) NOT NULL,
		OpeningDate DATE NOT NULL,
		StoreStatus VARCHAR(20) NOT NULL,

		CONSTRAINT PK_Stores
			PRIMARY KEY CLUSTERED (StoreKey),

		CONSTRAINT UQ_StoreID
			UNIQUE NONCLUSTERED (StoreID)
	)
END;
GO

/*==============================================================
  5. EMPLOYEES MASTER TABLE
==============================================================*/

IF OBJECT_ID(N'[master_data].[Employees]', N'U') IS NULL
BEGIN
	CREATE TABLE [master_data].[Employees](
		EmployeeKey INT IDENTITY(1,1) NOT NULL,
		EmployeeID VARCHAR(20) NOT NULL,
		EmployeeName NVARCHAR(150) NOT NULL,
		JoiningDate DATE NOT NULL,
		LeavingDate DATE NULL,
		EmploymentStatus VARCHAR(20) NOT NULL,
		StoreKey INT NOT NULL,

		CONSTRAINT PK_Employees
			PRIMARY KEY CLUSTERED(EmployeeKey),

		CONSTRAINT UQ_EmployeeID
			UNIQUE NONCLUSTERED (EmployeeID),

		CONSTRAINT CK_Employee_DateRange
			CHECK(LeavingDate IS NULL OR LeavingDate >= JoiningDate)
	)
END;
GO

/*==============================================================
  6. EMPLOYEE - STORE FOREIGN KEY
==============================================================*/
IF OBJECT_ID(N'[master_data].[Employees]', N'U') IS NOT NULL
AND OBJECT_ID(N'[master_data].[Stores]', N'U') IS NOT NULL
AND NOT EXISTS
(
	SELECT 1
	FROM sys.foreign_keys
	WHERE name = N'FK_Employees_Stores'
	AND parent_object_id = OBJECT_ID(N'[master_data].[Employees]')
)
BEGIN
	ALTER TABLE [master_data].[Employees]
	ADD CONSTRAINT [FK_Employees_Stores]
		FOREIGN KEY(StoreKey)
		REFERENCES [master_data].[Stores] (StoreKey);
END;
GO
