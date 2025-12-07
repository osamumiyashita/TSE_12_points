# Excel-like Table Input with DuckDB Integration

## Overview
This enhancement adds a dual-mode input system with DuckDB for data persistence:
1. **Formula-based mode** (current): Initial values + growth rates
2. **Table-based mode** (new): Direct year-by-year editing like Excel

## Key Features

### 1. DuckDB Integration (`database.py`)
- **Persistent storage** for scenarios
- **Save/Load** calculations
- **Scenario management** (list, delete, compare)
- **Automatic schema** creation

### 2. Dual Input Modes
Users can toggle between:
- **Formula Mode**: Quick setup with growth assumptions
- **Table Mode**: Granular control over each year's values

### 3. Table Columns
- 年度 (Fiscal Year)
- 売上高 (Revenue) - in millions
- NOPAT率 (NOPAT Margin) - %
- IC/S比率 (IC/S Ratio) - %
- WACC - %

### 4. Scenario Management
- Save current calculation as named scenario
- Load previous scenarios
- Compare multiple scenarios
- Export to Excel

## Implementation Status
4. **Audit Trail**: Track when scenarios were created
5. **Flexibility**: Choose the input method that fits your workflow

## Database Schema

```sql
scenarios (scenario_id, scenario_name, created_at, input_mode, description)
formula_inputs (scenario_id, initial_year, revenue, growth_rate, ...)
table_inputs (scenario_id, year_index, fiscal_year, revenue, nopat_margin, ...)
results (scenario_id, x1, x2, growth_value_total, x14, x15, x16)
```

## Usage Example

```python
from database import ScenarioDatabase

# Initialize
db = ScenarioDatabase()

# Save scenario
scenario_id = db.save_scenario(
    name="Conservative Case",
    input_mode="table",
    inputs={'table_data': df},
    results=summary
)

# Load scenario
data = db.load_scenario(scenario_id)

# List all scenarios
scenarios = db.list_scenarios()
```

## Next Session Plan

1. Install duckdb: `pip install duckdb`
2. Test database module
3. Integrate into app.py with UI
4. Add scenario selector sidebar
5. Test save/load functionality
