# PostgreSQL EDINET System Complete Backup Documentation
## Created: 2025-12-22
## Purpose: Complete system state before SaaS migration

---

## 🗄️ CURRENT POSTGRESQL DATABASE CONFIGURATION

### Connection Information
```yaml
Host: localhost
Port: 5432
Database: edinet
Username: postgres
Password: SecurePassword123!
Container: edinet-postgres (Docker)
```

### Docker Container Setup
```bash
# Container name: edinet-postgres
# Image: postgres:15-alpine
# Volume: postgres_data:/var/lib/postgresql/data
```

---

## 📊 DATABASE STRUCTURE AS OF 2025-12-22

### Schema: public (Master Data)

#### Table: edinet_master (9,087 records)
```sql
CREATE TABLE public.edinet_master (
    edinet_code VARCHAR PRIMARY KEY,    -- E-prefixed codes (E00012, etc.)
    company_name_jp VARCHAR,
    company_name_en VARCHAR,
    securities_code VARCHAR,             -- 4-digit codes (1301, etc.)
    industry_code_33 VARCHAR,
    industry_code_17 VARCHAR,
    scale_category VARCHAR,
    address TEXT,
    capital_amount BIGINT,
    accounting_standard VARCHAR,
    has_consolidated_subsidiaries BOOLEAN,
    submitter_type VARCHAR,
    listing_status VARCHAR,
    established_date DATE,
    fiscal_year_end VARCHAR,
    last_update TIMESTAMP
);
```

#### Table: import_history (9,924 records)
```sql
CREATE TABLE public.import_history (
    id SERIAL PRIMARY KEY,
    import_date TIMESTAMP,
    file_path TEXT,
    status VARCHAR,
    records_imported INTEGER,
    error_message TEXT
);
```

### Schema: edinet (Financial Data)

#### Table: financial_data (920,322 records as of 2025-10-26)
```sql
CREATE TABLE edinet.financial_data (
    id SERIAL PRIMARY KEY,
    edinet_code VARCHAR,          -- E-prefixed EDINET codes
    company_name_jp VARCHAR,
    source_file VARCHAR,
    element_id VARCHAR,
    element_name_jp TEXT,
    context_ref VARCHAR,
    period_label_jp VARCHAR,
    period_type VARCHAR,
    period_label VARCHAR,
    unit_ref VARCHAR,
    unit_label VARCHAR,
    value TEXT,                   -- Mixed: numbers and text markers
    value_numeric BIGINT,
    value_decimal NUMERIC,
    fiscal_year INTEGER,
    period_start_date DATE,
    fiscal_year_end DATE,
    submission_date DATE,
    data_category VARCHAR,
    data_subcategory VARCHAR
);
```

#### Table: import_log (595 records)
```sql
CREATE TABLE edinet.import_log (
    id SERIAL PRIMARY KEY,
    file_path TEXT,
    company_code VARCHAR,         -- Note: May contain E-codes (needs clarification)
    records_imported INTEGER,
    records_skipped INTEGER,
    import_status VARCHAR,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_seconds INTEGER
);
```

---

## 📁 FILE SYSTEM STRUCTURE

### Project Root
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\
```

### Downloaded EDINET Data
```
edinet_downloads/
├── zip/                    # Downloaded ZIP files from EDINET API
│   └── [595+ ZIP files]   # Format: S100RXXX_YYYY-MM-DD.zip
│
└── unzip/                  # Extracted data directories
    └── [595+ directories]  # Format: {securities_code}_{edinet_code}_yuho_{year}-{month}/
        └── XBRL_TO_CSV/    # Contains CSV files with financial data
```

### Target Companies List
```
edinet_downloads/company_code.csv    # 3,340 target companies (4-digit codes)
```

---

## 🐍 KEY PYTHON SCRIPTS IN SYSTEM

### Data Download & Processing
1. **claude_2025-10-26_edinet_downloader_fixed.py**
   - Downloads ZIP files from EDINET API
   - API: https://disclosure2dl.edinet-fsa.go.jp/searchdocument/codelist

2. **claude_2025-10-25_unzip_edinet.py**
   - Extracts ZIP files to directories
   - Creates structured directory format

3. **claude_2025-10-26_final_csv_import.py**
   - Main CSV import script
   - Handles UTF-16 encoding
   - Implements deduplication

### Database Management
1. **claude_2025-10-26_check_database_structure.py**
   - Verifies database structure
   - Checks table integrity

2. **claude_2025-10-26_monitor_import_progress.py**
   - Monitors import progress
   - Provides time estimates

3. **claude_2025-10-26_auto_rename_columns.py**
   - Standardizes column names
   - Maintains naming conventions

---

## 📋 DATA MAPPING RULES

### Code System Types
1. **EDINET Code**: E####### → Column: `edinet_code`
2. **Company Code**: #### → Column: `company_code`
3. **6-Digit Code**: ###### → Column: `6digit_company_code`

### CSV Column Mapping (Japanese → English)
```
要素ID          → element_id
項目名          → element_name_jp
コンテキストID   → context_ref
相対年度        → period_label_jp
連結・個別      → consolidation_type
期間・時点      → period_type
ユニットID      → unit_ref
単位           → unit_label
値             → value
```

---

## 🔄 CURRENT SYSTEM STATUS

### Statistics
- Total companies in master: 9,087
- Companies with imported data: 595
- Total financial records: 920,322
- Import log entries: 595
- Failed imports: Check import_log for status != 'completed'

### Recent Activity
- Last known import: 2025-10-26
- Database size: ~500 MB
- Processing time: ~10 minutes for 595 companies

---

## 💾 BACKUP COMMANDS

### Create Full Database Backup
```bash
# Windows Command
docker exec -t edinet-postgres pg_dump -U postgres edinet > "edinet_backup_%date:~-4%-%date:~4,2%-%date:~7,2%.sql"

# PowerShell
docker exec -t edinet-postgres pg_dump -U postgres edinet > "edinet_backup_$(Get-Date -Format 'yyyy-MM-dd').sql"
```

### Restore Database
```bash
docker exec -i edinet-postgres psql -U postgres edinet < edinet_backup.sql
```

### Export Specific Tables
```bash
# Export edinet_master
docker exec -t edinet-postgres pg_dump -U postgres -t public.edinet_master edinet > edinet_master.sql

# Export financial_data
docker exec -t edinet-postgres pg_dump -U postgres -t edinet.financial_data edinet > financial_data.sql
```

---

## 🔐 SECURITY NOTES

### Current Security Status
- No UUID implementation (using SERIAL IDs)
- No row-level security enabled
- Single-tenant system
- Local Docker deployment only

### Recommended Before Migration
1. Backup all data
2. Export table schemas
3. Document all custom functions/triggers
4. Save all Python scripts
5. Export Docker configurations

---

## 📝 CRITICAL PATHS TO PRESERVE

### Essential Documentation
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\obsidian\obsidian_db\etl_dwh\edinet_downloader\edinet_download_system_2025-10-27\
├── 0000.0_EDINET_ETL_System_Complete_Flow_2025-10-26_PK.md
├── claude_2025-10-28_CODE_SYSTEM_CRITICAL_REFERENCE_DK.md
└── claude_2025-10-28_EDINET_MASTER_EXECUTION_PLAN_PK.md
```

### Working Scripts Directory
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\
└── [All claude_2025-10-* scripts]
```

---

## ⚠️ IMPORTANT NOTES FOR MIGRATION

1. **Data Types**: All `value` columns are TEXT to handle mixed data
2. **Encoding**: CSV files use UTF-16 encoding
3. **Deduplication**: Uses ON CONFLICT DO NOTHING
4. **Natural Keys**: edinet_code + element_id + fiscal_year_end
5. **Docker**: System runs in containerized PostgreSQL

---

## 🚀 NEXT STEPS AFTER BACKUP

1. This documentation captures current state
2. Git commit will preserve this snapshot
3. Can rollback to this state if needed
4. Ready for SaaS migration with UUID implementation

---

END OF POSTGRESQL SYSTEM DOCUMENTATION - 2025-12-22