# TwinkleEyes — Work Item Register

## CWI Register

| CWI | Description | Status | Evidence |
|---|---|---|---|
| CWI-001 | Python Project Foundation | Completed | Commit `52d7575`, successful pytest execution and GitHub push |
| CWI-002 | SQL Server Connectivity | Completed | Commit `4e77b37`, successful pytest execution and GitHub push |
| CWI-003 | Database Foundation | Verified | SQL deployment script executed successfully twice;database configuration, schemas, tables and foreign key verified |
| CWI-004 | Employee Master Data Model | Planned | Not started |
| CWI-005 | Store Master Data Model | Planned | Not started |

---

## Active Work Item: CWI-003

**Objective:** Establish a reproducible SQL Server database foundation for TwinkleEyes, including database configuration, project schemas and initial master-data tables.

### Checklist

- [x] Create the `TwinkleEyes` database.
- [x] Configure the database recovery model as SIMPLE.
- [x] Create the project schemas.
- [x] Create the `master_data.Stores` table.
- [x] Create the `master_data.Employees` table.
- [x] Define primary keys and unique constraints.
- [x] Define the employee-to-store foreign key.
- [x] Create a reusable SQL deployment script.
- [x] Execute the deployment script successfully.
- [x] Execute the script again to verify rerunnable behaviour.
- [x] Verify database configuration and compatibility level.
- [x] Verify project schemas and master-data tables.
- [x] Verify the employee-to-store foreign key.
- [ ] Review SQL deployment script and Git changes.
- [ ] Update work-item closure evidence.
- [ ] Commit changes.
- [ ] Push changes to GitHub.

### Acceptance Criteria

- The `TwinkleEyes` database is created with the approved configuration.
- All four project schemas exist.
- Both master-data tables are created with the intended structure.
- Primary keys, unique constraints and the employee-to-store foreign key are defined.
- The SQL deployment script can be executed repeatedly without deployment errors.
- The deployment script is maintained in the Git repository.
- Relevant tests pass.
- Changes are committed and pushed to GitHub.

### Closure Evidence

**Implementation and database verification:**

- Database: `TwinkleEyes`
- Recovery model: `SIMPLE`
- Compatibility level: `170`
- Schemas verified: `master_data`, `sales`, `workforce`, `incentives`
- Tables verified: `master_data.Employees`, `master_data.Stores`
- Foreign key verified: `Employees.StoreKey → Stores.StoreKey`
- Initial deployment execution: Successful
- Repeat deployment execution: Successful

**Pending closure activities:**

- Review and preserve `sql/001_database_foundation.sql`.
- Review final Git changes.
- Update this register with the final commit evidence.
- Commit and push CWI-003 changes.

---

## Upcoming Work Items

| CWI | Description | Objective | Status |
|---|---|---|---|
| CWI-004 | Employee Master Data Model | Define and implement the employee master-data model and its business constraints. | Planned |
| CWI-005 | Store Master Data Model | Define and implement the store master-data model and its business constraints. | Planned |
