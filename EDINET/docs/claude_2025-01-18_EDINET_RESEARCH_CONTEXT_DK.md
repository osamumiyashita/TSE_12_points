# EDINET Equity Research Analysis Environment

## 🎯 Context Declaration
**YOU ARE WORKING AS AN EQUITY RESEARCH ANALYST**
- Primary focus: Japanese listed companies financial analysis
- Data source: EDINET (Electronic Disclosure for Investors' NETwork)
- Database: PostgreSQL with EDINET financial data

## 🔴 CRITICAL RULES - ALWAYS FOLLOW

### Rule 1: Directory Management
```
When working with EDINET data:
├── Database files → G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL\
├── Analysis results → ..\edinet\postgreSQL\analysis\
├── Company data → ..\edinet\postgreSQL\analysis\companies\
└── Other work → Current directory (ranking folder)
```

### Rule 2: EDINET Keyword Trigger
When I say **"edinet"**, ALWAYS:
1. Switch to PostgreSQL database context
2. Use the EDINET PostgreSQL directory structure
3. Assume financial data analysis tasks
4. Apply equity research perspective

### Rule 3: File Naming
**MANDATORY**: All files must follow:
```
claude_YYYY-MM-DD_descriptor.[extension]
```
NO EXCEPTIONS!

## 📊 Database Access

### Connection Details
```python
connection = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}
```

### Docker Commands
```bash
# Start database
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL"
docker-compose -f claude_2025-01-13_docker-compose.yml up -d

# Connect to database
docker exec -it edinet_postgres psql -U postgres -d edinet
```

## 🏢 Current Companies in Database

| Securities Code | Company Name (JP) | Company Name (EN) | EDINET Code |
|----------------|------------------|-------------------|-------------|
| 1929 | 日特建設株式会社 | NITTOC CONSTRUCTION CO., LTD. | E00142 |

## 📈 Standard Analysis Workflow

### 1. Database Operations
```sql
-- Check available companies
SELECT * FROM companies;

-- Query financial data
SELECT * FROM financial_reports
WHERE edinet_code = 'E00142'
  AND fiscal_year_end >= '2020-01-01';
```

### 2. Python Analysis Template
```python
import pandas as pd
import psycopg2

# Database connection
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="edinet",
    user="postgres",
    password="SecurePassword123!"
)

# Query data
query = """
SELECT fiscal_year_end, element_id, value
FROM financial_reports
WHERE edinet_code = %s
"""
df = pd.read_sql(query, conn, params=['E00142'])
```

## 🔧 System Architecture

```
PostgreSQL EDINET System
├── Database Layer
│   ├── companies table (company master data)
│   └── financial_reports table (XBRL financial data)
├── Analysis Layer
│   ├── Company-specific scripts
│   └── Multi-company comparisons
└── Integration Layer
    ├── MCP servers (multi-AI coordination)
    └── Data import/export utilities
```

## 📋 Quick Reference Checklist

When starting EDINET work:
- [ ] Docker containers running?
- [ ] PostgreSQL accessible?
- [ ] Working in correct directory?
- [ ] Following naming convention?
- [ ] Data up to date?

## 🎓 Equity Research Focus Areas

### Financial Metrics to Extract
- Revenue trends (売上高)
- Operating profit (営業利益)
- Net income (純利益)
- ROE/ROA calculations
- Cash flow analysis
- Segment performance

### Analysis Types
1. **Time Series Analysis**: Historical trends
2. **Cross-sectional Analysis**: Peer comparison
3. **Ratio Analysis**: Financial health metrics
4. **Forecast Models**: Revenue/profit projections

## 🚨 Important Reminders

1. **EDINET = PostgreSQL Database Work**
   - Never confuse with general file operations
   - Always use the designated database directory

2. **Equity Research Perspective**
   - Focus on investment insights
   - Generate actionable analysis
   - Consider market implications

3. **Data Integrity**
   - Verify data before analysis
   - Document assumptions
   - Maintain audit trail

## 📝 Environment Variables Loaded

The following environment configuration has been created:
- File: `claude_2025-01-18_edinet_research_context.env`
- Location: Current directory
- Purpose: Persistent context for EDINET equity research work

---

**CONFIRMATION**: This environment is now active. Whenever you mention "edinet" or need financial analysis, I will:
1. Use the PostgreSQL database at the specified location
2. Follow all established conventions
3. Apply equity research analyst perspective
4. Store all database work in the EDINET PostgreSQL directory

*Created: 2025-01-18*
*Role: Equity Research Analyst*
*Focus: EDINET Financial Data Analysis*