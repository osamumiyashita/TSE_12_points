# EDINET Database Excel Schema Documentation

## Overview
The EDINET database contains an `excel` schema that stores financial ranking and analysis data for Japanese companies. This schema is designed to integrate with Excel-based financial analysis workflows.

## Database Connection
```yaml
Host: localhost
Port: 5432
Database: edinet
User: postgres
Password: SecurePassword123!
```

## Schema Structure

### Schemas in EDINET Database
1. **edinet** - Financial data from EDINET filings
2. **excel** - Excel-integrated ranking and analysis data
3. **public** - Master data and core tables

## Excel Schema Tables

### 1. excel.roic_wacc_ranking

**Purpose**: Current ROIC-WACC rankings and financial metrics for companies

**Statistics**:
- Total Records: 2,918 companies
- Matched with edinet_master: 2,865 companies (98.2%)

**Key Columns** (63 total columns):

| Column Name | Data Type | Nullable | Description |
|------------|-----------|----------|-------------|
| id | integer | NOT NULL | Primary key (auto-increment) |
| securities_code | varchar(10) | NOT NULL | 4-digit securities code (e.g., "7201") |
| company_name | varchar(255) | NULL | Company name in Japanese |
| market_cap | numeric | NULL | Market capitalization |
| revenue | numeric | NULL | Revenue |
| operating_income | numeric | NULL | Operating income |
| operating_margin | numeric | NULL | Operating margin ratio |
| roe | numeric | NULL | Return on Equity |
| nopat_margin | numeric | NULL | Net Operating Profit After Tax margin |
| lean_invested_capital_ratio | numeric | NULL | Lean invested capital ratio |
| lean_roic | numeric(10,6) | NULL | Lean Return on Invested Capital |
| wacc | numeric(10,6) | NULL | Weighted Average Cost of Capital |
| lean_roic_wacc_ratio | numeric | NULL | Ratio of Lean ROIC to WACC |
| ranking | integer | NULL | Overall ranking |
| value_creation_ratio | numeric(10,6) | NULL | Value creation ratio |
| ranking_2 | integer | NULL | Secondary ranking |
| average_ranking | numeric | NULL | Average of multiple ranking methods |
| pbr | numeric(10,4) | NULL | Price-to-Book Ratio |
| pbr_est_by_roic_wacc | numeric | NULL | PBR estimated by ROIC-WACC model |
| pbr_est_by_value_creation | numeric | NULL | PBR estimated by value creation |
| pbr_estimated | numeric | NULL | Overall estimated PBR |
| upside | numeric(10,4) | NULL | Upside potential |
| net_income | numeric | NULL | Net income |
| shareholders_equity | numeric | NULL | Shareholders' equity |
| r_squared | numeric | NULL | R-squared (statistical measure) |
| unlevered_beta | numeric | NULL | Unlevered beta |
| leverage_ratio | numeric | NULL | Leverage ratio |
| risk_premium | numeric | NULL | Risk premium |
| after_tax_interest_rate | numeric | NULL | After-tax interest rate |
| cost_of_equity | numeric | NULL | Cost of equity |
| interest_bearing_debt | numeric | NULL | Interest-bearing debt |
| simple_roic | numeric | NULL | Simple ROIC calculation |
| average_upside | numeric | NULL | Average upside potential |
| per | numeric | NULL | Price-to-Earnings Ratio |
| value_creation_evaluation | text | NULL | Text evaluation of value creation |
| enterprise_value_creation | numeric | NULL | Enterprise value creation |
| previous_fiscal_year | integer | NULL | Previous fiscal year |
| plan_fiscal_year | integer | NULL | Planned fiscal year |
| coe | numeric | NULL | Cost of Equity (alternative) |
| debt_equity_ratio | numeric | NULL | Debt-to-Equity ratio |
| rsq | numeric | NULL | R-squared (alternative field) |
| listing_date | date | NULL | Stock listing date |
| mv | numeric | NULL | Market value |
| per_2 | numeric | NULL | Alternative PER calculation |
| tse_industry | varchar(100) | NULL | TSE industry classification |
| tse_section | varchar(50) | NULL | TSE section (Prime/Standard/Growth) |
| en_name | varchar(255) | NULL | Company name in English |
| total_invested_capital | numeric | NULL | Total invested capital |
| invested_capital_revenue_ratio | numeric | NULL | Invested capital to revenue ratio |
| business_invested_capital | numeric | NULL | Business invested capital |
| business_inv_capital_ratio | numeric | NULL | Business invested capital ratio |
| improvement_period_flag | varchar(50) | NULL | Improvement period flag |
| index_value | numeric | NULL | Index value |
| improvement_period_flag_2 | varchar(50) | NULL | Secondary improvement flag |
| created_at | timestamp | NULL | Record creation timestamp |
| updated_at | timestamp | NULL | Record update timestamp |

**Constraints**:
- PRIMARY KEY: `roic_wacc_ranking_pkey` on `id`
- UNIQUE: `unique_securities_code` on `securities_code`
- CHECK constraints for data validation

### 2. excel.roic_wacc_ranking_history

**Purpose**: Historical snapshots of ranking data for trend analysis

**Statistics**:
- Total Records: 2,918
- Snapshot Dates: Currently 1 snapshot (2025-10-30)

**Structure**: Same columns as `roic_wacc_ranking` plus:
- `history_id` (integer): Primary key for history records
- `snapshot_date` (date): Date when snapshot was taken

## Sample Data

### Top 10 Companies by Ranking

| Code | Company | Lean ROIC | WACC | PBR | Upside | Rank |
|------|---------|-----------|------|-----|--------|------|
| 4177 | i-plug | 5.69 | 0.07 | 3.99 | 0.69 | 4 |
| 9272 | ブティックス | 2.65 | 0.07 | 6.21 | 0.79 | 7 |
| 4060 | rakumo | 2.52 | 0.10 | 3.52 | 1.34 | 11 |
| 9552 | M&A総合HD | 1.95 | 0.09 | 11.32 | 1.12 | 13 |
| 4377 | ワンキャリア | 2.21 | 0.10 | 9.76 | 0.48 | 15 |
| 148A | ハッチ・ワーク | 1.44 | 0.07 | 5.91 | 0.33 | 18 |
| 3979 | うるる | 1.66 | 0.08 | 3.59 | 0.68 | 23 |
| 5575 | Globee | 1.89 | 0.10 | 5.15 | 0.66 | 25 |
| 2127 | 日本M&AセンターHD | 1.35 | 0.08 | 5.85 | 1.85 | 27 |
| 3092 | ZOZO | 0.75 | 0.05 | 15.07 | 0.62 | 33 |

## Relationships with Other Tables

### Connection to edinet_master
- The `securities_code` in `excel.roic_wacc_ranking` links to `securities_code` in `public.edinet_master`
- 2,865 out of 2,918 companies (98.2%) have matching records in edinet_master
- This enables joining financial metrics with company master data

### Integration Points
1. **edinet.financial_data_jp**: Can join on company codes for detailed financial data
2. **public.financial_reports**: Contains source financial statements
3. **public.companies**: Alternative company master table

## Key Financial Metrics Explained

### ROIC (Return on Invested Capital)
- **lean_roic**: Lean ROIC calculation focusing on operational efficiency
- **simple_roic**: Traditional ROIC calculation
- Higher ROIC indicates better capital efficiency

### WACC (Weighted Average Cost of Capital)
- Represents the company's cost of capital
- Used as hurdle rate for investment decisions
- Companies with ROIC > WACC are creating value

### Value Creation Metrics
- **lean_roic_wacc_ratio**: Key indicator of value creation (should be > 1)
- **value_creation_ratio**: Alternative value creation measure
- **enterprise_value_creation**: Enterprise-level value creation

### Valuation Metrics
- **pbr**: Actual Price-to-Book Ratio
- **pbr_estimated**: Model-estimated PBR
- **upside**: Potential upside based on model (positive = undervalued)

## Usage Examples

### Query 1: Find Undervalued Companies
```sql
SELECT
    securities_code,
    company_name,
    lean_roic,
    wacc,
    pbr,
    upside,
    ranking
FROM excel.roic_wacc_ranking
WHERE upside > 1.0  -- More than 100% upside
AND lean_roic > wacc  -- Creating value
ORDER BY ranking
LIMIT 20;
```

### Query 2: Track Historical Changes
```sql
SELECT
    r.securities_code,
    r.company_name,
    r.ranking as current_rank,
    h.ranking as historical_rank,
    r.ranking - h.ranking as rank_change
FROM excel.roic_wacc_ranking r
JOIN excel.roic_wacc_ranking_history h
    ON r.securities_code = h.securities_code
WHERE h.snapshot_date = '2025-10-30'
ORDER BY ABS(r.ranking - h.ranking) DESC
LIMIT 20;
```

### Query 3: Industry Analysis
```sql
SELECT
    tse_industry,
    COUNT(*) as company_count,
    AVG(lean_roic) as avg_roic,
    AVG(wacc) as avg_wacc,
    AVG(pbr) as avg_pbr
FROM excel.roic_wacc_ranking
WHERE tse_industry IS NOT NULL
GROUP BY tse_industry
ORDER BY AVG(lean_roic - wacc) DESC;
```

## Data Update Process

1. **Data Source**: Financial data from EDINET filings and market data
2. **Update Frequency**: Appears to be periodic (check `updated_at` timestamps)
3. **History Tracking**: Snapshots saved to `roic_wacc_ranking_history`
4. **Data Quality**: 98.2% match rate with master data indicates good quality

## Notes and Considerations

1. **Character Encoding**: Some Japanese company names may have encoding issues (showing as garbled text)
2. **Null Values**: Many financial metrics can be NULL - handle appropriately in queries
3. **Data Types**: All financial values use `numeric` type for precision
4. **Unique Constraint**: Each securities_code can only appear once in the current ranking table

## Maintenance Commands

### Check Data Freshness
```sql
SELECT
    MAX(updated_at) as last_update,
    COUNT(DISTINCT DATE(updated_at)) as update_days
FROM excel.roic_wacc_ranking;
```

### Verify Data Integrity
```sql
-- Check for duplicate securities codes
SELECT securities_code, COUNT(*)
FROM excel.roic_wacc_ranking
GROUP BY securities_code
HAVING COUNT(*) > 1;

-- Check for orphaned records
SELECT COUNT(*)
FROM excel.roic_wacc_ranking r
LEFT JOIN public.edinet_master m
    ON r.securities_code = m.securities_code
WHERE m.securities_code IS NULL;
```

## Created
- Date: 2025-12-08
- By: Claude (Anthropic)
- Purpose: Document Excel schema structure in EDINET database