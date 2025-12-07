# Coding Guidelines for GCC9BOX Project

## Database Operations

### Primary Rule: **USE SQL AS MUCH AS POSSIBLE**

When working with DuckDB in this project, always prefer SQL-based solutions over Python loops and data manipulation.

### Guidelines:

1. **Batch Operations**: Use SQL for batch operations instead of Python loops
   - ✅ Good: `DELETE FROM table WHERE id IN (?, ?, ?)`
   - ❌ Bad: `for id in ids: execute("DELETE FROM table WHERE id = ?")`

2. **Data Transformations**: Use SQL window functions, aggregations, and CTEs
   - ✅ Good: Use `PIVOT`, `UNPIVOT`, window functions
   - ❌ Bad: Load data into pandas and transform with Python

3. **Filtering and Joins**: Let the database do the work
   - ✅ Good: Use `WHERE`, `JOIN`, `GROUP BY` in SQL
   - ❌ Bad: Load all data and filter in Python

4. **SQL File Organization**:
   - Store all SQL queries in the `sql/` directory
   - Use descriptive filenames (e.g., `delete_multiple_scenarios.sql`)
   - Cache SQL file contents in `database.py` to avoid repeated I/O

5. **Performance Considerations**:
   - Use parameterized queries to prevent SQL injection
   - Use transactions for multi-step operations
   - Leverage DuckDB's columnar storage and vectorized execution

### Examples:

**Bad Practice:**
```python
for scenario_id in scenario_ids:
    db.delete_scenario(scenario_id)
```

**Good Practice:**
```python
db.delete_scenarios_batch(scenario_ids)  # Uses SQL: DELETE WHERE id IN (...)
```

## Code Structure

- **database.py**: All database operations, uses SQL from `sql/` directory
- **calculations.py**: Business logic and financial calculations
- **app.py**: UI layer only, minimal business logic

## Always Remember:
**If it can be done in SQL, it MUST be done in SQL!**

---

## Balanced Approach (Pragmatic Guidelines)

### ✅ **USE SQL FOR:**
- **CRUD Operations**: Create, Read, Update, Delete
- **Data Retrieval**: SELECT with WHERE, JOIN, GROUP BY
- **Batch Operations**: Multi-row INSERT, UPDATE, DELETE
- **Aggregations**: SUM, AVG, COUNT, window functions
- **Filtering & Sorting**: Database-level operations
- **Data Storage**: All persistence operations

### ✅ **USE PYTHON FOR:**
- **Complex Iterative Calculations**: Year-over-year financial projections (`calculations.py`)
  - Reason: More readable and maintainable than recursive CTEs for 11-year projections
- **UI Logic**: Streamlit state management, user interactions (`app.py`)
- **Data Formatting for Display**: Pandas transformations for UI presentation
- **Business Logic**: Complex conditional logic that's clearer in Python

### 🎯 **Decision Framework:**
Ask yourself:
1. **Is it a data operation?** → Use SQL
2. **Is it complex iterative logic?** → Use Python (if clearer)
3. **Is it UI-related?** → Use Python
4. **Can SQL do it in one query?** → Use SQL
5. **Would SQL require 5+ CTEs?** → Consider Python

### 📁 **File Responsibilities:**
- **`database.py`**: All SQL operations, data persistence, CRUD
- **`calculations.py`**: Financial modeling, iterative calculations
- **`app.py`**: UI only, minimal business logic
- **`sql/`**: All SQL queries, organized by operation

### ⚡ **Performance Rule:**
- Batch operations (100+ items) → **ALWAYS SQL**
- Single calculations (1-11 items) → **Python is fine**

**Bottom Line: Use the right tool for the job. SQL for data, Python for complex logic.**
