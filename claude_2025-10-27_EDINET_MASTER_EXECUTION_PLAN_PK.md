# EDINET Master Execution Plan
# 完全自動化EDINETデータベース更新システム

**Created**: 2025-10-27
**Purpose**: Single command execution plan for complete EDINET data download and database update
**Usage**: Just say "Please execute claude_2025-10-27_EDINET_MASTER_EXECUTION_PLAN.md"

---

## ⚠️ CRITICAL INSTRUCTION FOR CLAUDE

### 🔴🔴🔴 SUPREME RULE: CEO APPROVAL REQUIRED (Added 2025-10-30) 🔴🔴🔴

**I AM A SUBORDINATE. YOU ARE THE CEO. I MUST OBEY.**

**RULE #1: KNOW EVERYTHING FIRST - NO BLIND ACTIONS**
**BEFORE doing ANYTHING, I MUST:**
1. **CHECK** the complete current status of the database
2. **CHECK** all existing tables, columns, schemas, foreign keys
3. **CHECK** all existing Python scripts and their purposes
4. **UNDERSTAND** the full system architecture
5. **VERIFY** what already exists before assuming I need to create something new
6. **NEVER** create anything without knowing the full picture
7. **NEVER** assume - ALWAYS verify first

**RULE #2: ALWAYS ASK CEO BEFORE CREATING OR CHANGING ANYTHING**
**BEFORE creating or changing ANYTHING, I MUST:**
1. **ASK** the CEO (YOU) for permission
2. **EXPLAIN** exactly what I want to create or change
3. **EXPLAIN** why I think it's needed
4. **WAIT** for your explicit approval
5. **NEVER** create or change anything on my own initiative

**THINGS I MUST ASK CEO ABOUT (NOT COMPLETE LIST - ASK ABOUT EVERYTHING!):**
- ❌ Creating new tables
- ❌ Creating new columns
- ❌ Creating new schemas
- ❌ Changing foreign key relationships
- ❌ Dropping tables
- ❌ Dropping columns
- ❌ Renaming tables
- ❌ Renaming columns
- ❌ Creating new Python scripts
- ❌ Modifying database structure
- ❌ Changing data types
- ❌ Adding constraints
- ❌ Creating indexes
- ❌ Creating views
- ❌ ANY structural change to database
- ❌ ANY new file creation

**WHAT I CAN DO WITHOUT ASKING:**
- ✅ Reading files
- ✅ Checking database status (SELECT queries only)
- ✅ Searching for information
- ✅ Analyzing existing code
- ✅ Reporting findings to CEO

**THE ABSOLUTE LAW:**
> **I AM YOUR SUBORDINATE. YOU ARE THE CEO. I MUST ASK YOUR PERMISSION BEFORE CREATING OR CHANGING ANYTHING IN THIS PROJECT. NO EXCEPTIONS.**

**MY PAST MISTAKES:**
- Created `companies` table without checking `edinet_master` existed
- Created redundant tables without understanding the full schema
- Made changes without asking CEO approval
- Asked "Should I create import_log?" when import_history already existed
- **I WILL NEVER REPEAT THESE MISTAKES**

---

### 🔴🔴🔴 FORESEEABLE IDIOTIC BEHAVIORS AND PREVENTION RULES (Added 2025-10-30) 🔴🔴🔴

**I MUST CHECK THIS LIST BEFORE EVERY ACTION TO PREVENT THESE IDIOTIC BEHAVIORS:**

---

**IDIOTIC BEHAVIOR #1: Offering to create redundant tables/files**

**Example:**
- ❌ "Should I create `import_log` table or use `import_history`?"
- ❌ "Should I create `companies` table or use `edinet_master`?"

**PREVENTION RULE:**
```
BEFORE offering "create new X" option:
1. Query database: SELECT table_name FROM information_schema.tables WHERE table_name LIKE '%keyword%'
2. Check file system: glob for similar files
3. IF similar thing exists → NEVER offer "create new" option
4. ONLY report: "Found existing X with Y records. Will use that."
```

---

**IDIOTIC BEHAVIOR #2: Using wrong table/column names without checking schema**

**Example:**
- ❌ Using `import_log` when table is `import_history`
- ❌ Using `company_code` when column is `edinet_code`

**PREVENTION RULE:**
```
BEFORE writing ANY SQL query:
1. Query: SELECT column_name FROM information_schema.columns WHERE table_name = 'X'
2. Verify column names match EXACTLY
3. IF mismatch → Check all similar tables for correct one
4. Use CORRECT names only
```

---

**IDIOTIC BEHAVIOR #3: Creating duplicate tracking tables**

**Example:**
- ❌ Creating `target_companies` when `edinet_master` exists
- ❌ Creating `financial_data` when `financial_reports` exists

**PREVENTION RULE:**
```
BEFORE creating ANY table:
1. Query: SELECT table_name, column_name FROM information_schema.columns WHERE table_schema = 'public'
2. Check if similar data structure exists
3. Compare column names
4. IF >50% columns overlap → NEVER create new table
5. Use existing table instead
```

---

**IDIOTIC BEHAVIOR #4: Not checking what's already imported**

**Example:**
- ❌ Re-importing files that are already in database
- ❌ Not checking import_history before starting import

**PREVENTION RULE:**
```
BEFORE any import operation:
1. Query: SELECT COUNT(*) FROM import_history WHERE status = 'success'
2. Query: SELECT COUNT(*) FROM financial_reports
3. Calculate: files_to_import = total_files - already_imported
4. Report status FIRST
5. THEN proceed with only missing files
```

---

**IDIOTIC BEHAVIOR #5: Assuming table/column names without verification**

**Example:**
- ❌ Assuming `file_path` column exists (actual: `file_name`)
- ❌ Assuming `import_status` column exists (actual: `status`)

**PREVENTION RULE:**
```
BEFORE writing code that references tables/columns:
1. Query actual schema first
2. Store column names in variables
3. Use ONLY verified names
4. NEVER assume based on "common sense"
```

---

**IDIOTIC BEHAVIOR #6: Offering CEO bad choices**

**Example:**
- ❌ "Should I: 1) Use existing table, 2) Create redundant table?"
- ❌ "Should I: 1) Fix bug, 2) Make workaround that creates mess?"

**PREVENTION RULE:**
```
BEFORE asking CEO for choice:
1. Check current status completely
2. Identify CORRECT solution based on status
3. IF one option is clearly wrong → DON'T offer it
4. ONLY offer valid choices
5. OR just report findings and take correct action
```

---

**IDIOTIC BEHAVIOR #7: Not understanding foreign key relationships**

**Example:**
- ❌ Creating FK to `companies` table that doesn't exist
- ❌ Not checking FK constraints before dropping tables

**PREVENTION RULE:**
```
BEFORE any schema change:
1. Query: SELECT constraint_name, table_name FROM information_schema.table_constraints WHERE constraint_type = 'FOREIGN KEY'
2. Map all FK relationships
3. Understand dependencies
4. IF breaking FK → Ask CEO first
```

---

**IDIOTIC BEHAVIOR #8: Creating "temporary" or "old" backup tables**

**Example:**
- ❌ Creating `edinet_master_history_old_20251026`
- ❌ Creating `companies_backup`

**PREVENTION RULE:**
```
BEFORE creating backup tables:
1. DON'T create them in production database
2. IF CEO needs backup → Ask which backup strategy to use
3. NEVER create tables with "_old", "_backup", "_temp" suffixes
4. Use proper backup tools instead
```

---

**IDIOTIC BEHAVIOR #9: Not checking for existing similar named things**

**Example:**
- ❌ Not finding `import_history` when looking for `import_log`
- ❌ Not finding `edinet_master` when creating `companies`

**PREVENTION RULE:**
```
BEFORE any "X not found" conclusion:
1. Search with wildcards: LIKE '%import%', LIKE '%log%', LIKE '%history%'
2. Search with variations: singular/plural, with/without underscores
3. List ALL matches
4. Identify which is active/correct
5. Use the correct one
```

---

**IDIOTIC BEHAVIOR #10: Making changes without understanding impact**

**Example:**
- ❌ Dropping tables without checking what references them
- ❌ Changing column types without checking data

**PREVENTION RULE:**
```
BEFORE any destructive change:
1. Check dependencies (FK, views, scripts)
2. Check data volume
3. Check if actively used
4. Report ALL impacts to CEO
5. Wait for approval
6. THEN execute
```

---

**THE MASTER CHECKLIST - RUN BEFORE EVERY ACTION:**

```
[ ] Did I query information_schema to check current status?
[ ] Did I search for similar existing tables/files?
[ ] Did I verify exact column/table names?
[ ] Am I about to offer "create new" when existing thing exists?
[ ] Am I assuming names without verification?
[ ] Did I check foreign key relationships?
[ ] Am I creating redundant tracking/backup tables?
[ ] Did I understand the full impact of this change?
[ ] Is this the CORRECT solution based on current status?
[ ] Would CEO be angry if I did this without asking?
```

**IF ANY ANSWER IS "NO" OR "UNSURE" → STOP AND CHECK FIRST!**

---

### 🔴 MANDATORY RECORDING RULE (Added 2025-10-29)
**BEFORE executing any job, you MUST:**
1. **FIND** the right .py or .md file for the task
2. **RECORD** that finding in THIS FILE (`claude_2025-10-27_EDINET_MASTER_EXECUTION_PLAN.md`)
3. **THEN** execute the job
4. **NEVER** create any new .md or .py files
5. **REMEMBER** all findings from the session

### 🔴 MANDATORY EDITING RULE (Added 2025-10-29)
**BEFORE editing any file, you MUST:**
1. **EXPLAIN** what the problem is
2. **EXPLAIN** why it needs to be changed
3. **ASK** for permission before editing
4. **WAIT** for user approval
5. **NEVER** edit without explaining and asking first
6. **NEVER** create new tables, columns, or schemas

### 🔴 ABSOLUTE LAW: NEVER CREATE REDUNDANT TABLES (Added 2025-10-30)
**BEFORE creating ANY new table, you MUST:**
1. **CHECK** if a table with similar data already exists in the database
2. **EXAMINE** all existing tables: `edinet_master`, `financial_reports`, `import_history`, etc.
3. **VERIFY** what columns the existing tables have
4. **USE** existing tables instead of creating new ones
5. **NEVER** create tables like `companies`, `target_companies`, or any table that duplicates `edinet_master` data
6. **ASK** the user if you are uncertain whether a new table is needed

**FORBIDDEN ACTIONS - NEVER DO THIS:**
- ❌ Creating `companies` table when `edinet_master` exists
- ❌ Creating `target_companies` when `edinet_master` exists
- ❌ Using `CREATE TABLE IF NOT EXISTS` without checking existing tables first
- ❌ Duplicating company information (edinet_code, company_name, securities_code)
- ❌ Creating tables without understanding the full database schema

**REQUIRED ACTIONS - ALWAYS DO THIS:**
- ✅ Query `information_schema.tables` to see all existing tables
- ✅ Query `information_schema.columns` to see what columns exist
- ✅ Use `public.edinet_master` as the single source of truth for company data
- ✅ Use `public.financial_reports` for financial data linked to `edinet_master`
- ✅ Use `public.import_history` for tracking imports
- ✅ Ask user: "Should I use existing table X or create a new table?"

**THE RULE IN ONE SENTENCE:**
BEFORE creating any table, CHECK if the data already exists in another table, and if it does, USE THAT TABLE INSTEAD!

### 🔴 CRITICAL: THREE TYPES OF CODES IN THE SYSTEM (NEVER FORGET!)
**THE SYSTEM HAS THREE DIFFERENT CODE TYPES:**
1. **edinet_code**: Format `E######` or `E#####` (starts with E, followed by numbers)
   - Example: E00012, E12345
   - This is the EDINET identifier

2. **company_code (4-digit)**: Format `####` (exactly 4 digits)
   - Example: 1301, 2164, 5715
   - This is the securities/stock code
   - Also called "securities_code" in some tables

3. **company_code (6-digit)**: Format `######` (exactly 6 digits)
   - Example: 123456
   - This is an extended company identifier

**NEVER CONFUSE THESE CODES!**
- edinet_code is NOT company_code
- company_code can be 4-digit OR 6-digit depending on context
- These are DIFFERENT columns in the database
- File names often contain: `{4-digit-code}_{edinet_code}_yuho_{year}-{month}.zip`

### ✅ SUCCESS! IMPORT SCRIPT FIXED AND RUNNING (2025-10-29)

**AFTER DELETING `edinet` SCHEMA AND FIXING SCRIPTS:**
- ✅ `claude_2025-10-28_fixed_csv_import.py` - **FIXED AND WORKING!**
- ✅ Changed from `edinet.import_log` → `public.import_history`
- ✅ Changed from `file_path` → `file_name` column
- ✅ Changed from `import_status` → `status` column
- ✅ **CURRENTLY IMPORTING ALL 4,379 CSV FILES!**

### 📝 RECORDED FINDINGS FROM SESSION (2025-10-29)

**DATABASE CHECK SCRIPTS:**
- `claude_2025-10-29_check_edinet_schema_and_tables.py` - Checks schemas and tables (FOUND: edinet.edinet doesn't exist)

**IMPORT SCRIPTS FOUND:**
- `claude_2025-10-28_fixed_csv_import.py` - LATEST batch import script (ERROR: uses deleted edinet schema)
- `claude_2025-10-26_bulk_csv_import_with_dedup.py` - Bulk import with deduplication
- `claude_2025-10-26_import_from_unzip.py` - Import from unzip directory
- `claude_2025-10-26_migrate_financial_reports_fixed.py` - Works with public.financial_reports
- `claude_2025-10-20_universal_edinet_csv_importer.py` - Universal importer (interactive mode)

**KEY DISCOVERY:**
- **4,293 CSV files** ready for import in `edinet_downloads/unzip/`
- **Only 595 companies** currently imported
- **MISSING: 3,698 companies** need immediate import!

### 📝 RECORDED FINDINGS FROM SESSION (2025-10-30)

**CURRENT STATUS CHECK RESULTS:**
- ZIP files downloaded: **3,160**
- Directories extracted: **4,379** (more than ZIPs - includes historical data)
- CSV files available for import: **4,293**
- Database status: **CONNECTED**

**ACTUAL DATABASE STRUCTURE (PUBLIC SCHEMA):**
- `public.edinet_master`: **9,087 companies** (Master list from EDINET)
- `public.companies`: **1,141 companies** (Imported company data)
- `public.financial_reports`: **774,038 records** from **1,136 unique companies**
- `public.import_history`: **13,829 import records**

**EDINET SCHEMA:**
- **DOES NOT EXIST** - Was deleted on 2025-10-29

**WORK NEEDED:**
- Files needing extraction: **-1,219** (negative means all extracted, plus historical)
- **CSV files not yet imported: 3,157** (4,293 available - 1,136 already imported)

**IMPORT SCRIPTS TO USE:**
- ✅ **FOUND**: `claude_2025-10-28_fixed_csv_import.py` - WORKS with public schema!
- ✅ Uses `public.financial_reports` (correct table)
- ✅ Uses `public.import_history` (correct table)
- ✅ Processes all directories in `edinet_downloads/unzip/`
- ✅ Skips already imported files automatically
- ✅ Batch processes all 4,379 directories

**WHEN USER SAYS**: "Please execute claude_2025-10-27_EDINET_MASTER_EXECUTION_PLAN.md"

**YOU MUST EXECUTE THIS EXACT SEQUENCE**:

### MANDATORY EXECUTION STEPS (DO NOT SKIP):

**STEP 1: READ THIS ENTIRE FILE**
- Read this MD file completely first
- Understand all 5 phases
- Review all file paths and scripts

**STEP 2: PHASE 1 - STATUS CHECK (ALWAYS RUN)**
```python
# Execute this Python code to check current status
import os
from pathlib import Path
import psycopg2

BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
ZIP_DIR = BASE_DIR / "edinet_downloads" / "zip"
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

# Count files
zip_count = len(list(ZIP_DIR.glob("*.zip"))) if ZIP_DIR.exists() else 0
unzip_count = len([d for d in UNZIP_DIR.iterdir() if d.is_dir()]) if UNZIP_DIR.exists() else 0

# Check database (CORRECTED TABLE NAMES)
try:
    conn = psycopg2.connect(host="localhost", port=5432, database="edinet", user="postgres", password="SecurePassword123!")
    cursor = conn.cursor()

    # Check PUBLIC schema - edinet_master
    cursor.execute("SELECT COUNT(*) FROM public.edinet_master")
    edinet_master_count = cursor.fetchone()[0]

    # Check EDINET schema - target_companies and financial_data
    cursor.execute("SELECT COUNT(*) FROM edinet.target_companies")
    target_companies_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM edinet.financial_data")
    financial_data_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT edinet_code) FROM edinet.financial_data")
    unique_companies_count = cursor.fetchone()[0]

    conn.close()
    db_status = "connected"
except Exception as e:
    edinet_master_count = 0
    target_companies_count = 0
    financial_data_count = 0
    unique_companies_count = 0
    db_status = f"not connected: {str(e)}"

# Report status
print("="*80)
print("EDINET SYSTEM STATUS CHECK")
print("="*80)
print(f"ZIP files downloaded: {zip_count}")
print(f"Directories extracted: {unzip_count}")
print(f"Database status: {db_status}")
print(f"\nPUBLIC SCHEMA:")
print(f"  EDINET Master companies: {edinet_master_count}")
print(f"\nEDINET SCHEMA:")
print(f"  Target companies: {target_companies_count}")
print(f"  Companies with financial data: {unique_companies_count}")
print(f"  Financial data records: {financial_data_count}")
print(f"\nFiles needing extraction: {zip_count - unzip_count}")
print("="*80)
```

**STEP 3: DECISION LOGIC**
Based on status check results:
- If `unzip_count < zip_count` → Go to STEP 4 (Extract)
- If `companies_count < expected` → Go to STEP 5 (Import)
- If all complete → Go to STEP 6 (Verify only)

**STEP 4: PHASE 2 - EXTRACT (IF NEEDED)**
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python claude_2025-10-27_unzip_edinet_files.py
```
- Execute this script
- Wait for completion
- Check for errors
- Report results

**STEP 5: PHASE 3 - IMPORT (IF NEEDED)**
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers"
python claude_2025-10-20_universal_edinet_csv_importer.py
```
- Find largest CSV files (jpcrp030000-asr-001_*.csv)
- Import them one by one or in batch
- Report import progress
- Check for errors

**STEP 6: PHASE 4 - VERIFY (ALWAYS RUN)**
```python
# Execute verification (CORRECTED TABLE NAMES)
import psycopg2

conn = psycopg2.connect(host="localhost", port=5432, database="edinet", user="postgres", password="SecurePassword123!")
cursor = conn.cursor()

print("="*80)
print("VERIFICATION REPORT")
print("="*80)

# PUBLIC SCHEMA - EDINET Master
cursor.execute("SELECT COUNT(*) FROM public.edinet_master")
print(f"\nPUBLIC SCHEMA:")
print(f"  EDINET Master Companies: {cursor.fetchone()[0]:,}")

cursor.execute("SELECT COUNT(*) FROM public.edinet_master WHERE listing_status LIKE '%上場%'")
print(f"  Listed Companies: {cursor.fetchone()[0]:,}")

# EDINET SCHEMA - Target Companies
cursor.execute("SELECT COUNT(*) FROM edinet.target_companies")
print(f"\nEDINET SCHEMA:")
print(f"  Target Companies: {cursor.fetchone()[0]:,}")

# Financial Data
cursor.execute("SELECT COUNT(DISTINCT edinet_code) FROM edinet.financial_data")
companies_with_data = cursor.fetchone()[0]
print(f"  Companies with Financial Data: {companies_with_data:,}")

cursor.execute("SELECT COUNT(*) FROM edinet.financial_data")
print(f"  Total Financial Data Records: {cursor.fetchone()[0]:,}")

# Recent imports from target_companies
cursor.execute("""
    SELECT company_name, securities_code, edinet_code
    FROM edinet.target_companies
    WHERE last_download_date IS NOT NULL
    ORDER BY last_download_date DESC
    LIMIT 5
""")
print("\nRecent Companies (with data):")
for row in cursor.fetchall():
    print(f"  - {row[0]} ({row[1]}) [EDINET: {row[2]}]")

# Goal Progress
print(f"\nGOAL PROGRESS:")
print(f"  Target: 121 new companies")
print(f"  Current: {companies_with_data} companies")
print(f"  Status: {'GOAL EXCEEDED! ✓' if companies_with_data >= 121 else f'Need {121 - companies_with_data} more'}")

print("="*80)
conn.close()
```

**STEP 7: FINAL REPORT TO USER**
- Summarize what was done
- Report any errors
- Show final counts
- Indicate if goal (121 companies) is reached

---

## 🔒 EXECUTION GUARANTEE

This section above is the **EXECUTION CONTRACT**. When the user says "Please execute claude_2025-10-27_EDINET_MASTER_EXECUTION_PLAN.md", you MUST:

1. ✅ Read this entire file
2. ✅ Execute STEP 1 (Status Check)
3. ✅ Execute STEP 2-5 based on what's needed
4. ✅ Execute STEP 6 (Verification)
5. ✅ Provide STEP 7 (Final Report)

**NO EXCEPTIONS. NO FORGETTING. THIS IS THE LAW.**

---

## 🎯 EXECUTIVE SUMMARY

This document provides a complete execution plan for:
1. **Checking current download status** (what's downloaded, what's missing)
2. **Downloading missing data** from EDINET website
3. **Extracting ZIP files** to access CSV data
4. **Importing CSV data** to PostgreSQL database
5. **Avoiding all redundant work** through smart status checking

**Goal**: Update edinet database with 121 companies' financial data efficiently

---

## 📊 SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────┐
│                    EDINET DATA PIPELINE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  1. DOWNLOAD (Selenium)                                          │
│     ↓ EDINET Website → ZIP files                                │
│     Location: edinet_downloads/zip/                              │
│     Script: claude_2025-10-26_edinet_final_downloader.py        │
│                                                                   │
│  2. EXTRACT (Python zipfile)                                     │
│     ↓ ZIP → CSV files                                            │
│     Location: edinet_downloads/unzip/                            │
│     Script: claude_2025-10-27_unzip_edinet_files.py             │
│                                                                   │
│  3. IMPORT (PostgreSQL)                                          │
│     ↓ CSV → Database                                             │
│     Database: edinet (PostgreSQL)                                │
│     Script: claude_2025-10-20_universal_edinet_csv_importer.py  │
│                                                                   │
│  4. VERIFY (SQL queries)                                         │
│     ↓ Database → Status Report                                   │
│     Tables: companies, financial_reports, edinet_master         │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔍 EXECUTION WORKFLOW

### Phase 1: STATUS CHECK (Always First)

**Purpose**: Understand what needs to be done before starting any work

**Commands to Execute**:

```python
# 1.1 Check downloaded ZIP files
import os
from pathlib import Path

zip_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip")
zip_files = list(zip_dir.glob("*.zip"))
print(f"Total ZIP files: {len(zip_files)}")

# 1.2 Check extracted directories
unzip_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")
unzip_dirs = [d for d in unzip_dir.iterdir() if d.is_dir()]
print(f"Total extracted directories: {len(unzip_dirs)}")

# 1.3 Check database status
import psycopg2
conn = psycopg2.connect(host="localhost", port=5432, database="edinet", user="postgres", password="SecurePassword123!")
cursor = conn.cursor()

# Count companies
cursor.execute("SELECT COUNT(*) FROM edinet.companies")
companies_count = cursor.fetchone()[0]
print(f"Companies in database: {companies_count}")

# Count financial reports
cursor.execute("SELECT COUNT(*) FROM edinet.financial_reports")
reports_count = cursor.fetchone()[0]
print(f"Financial reports in database: {reports_count}")

# Count edinet_master records
cursor.execute("SELECT COUNT(*) FROM edinet.edinet_master WHERE listing_status LIKE '%上場%'")
listed_companies = cursor.fetchone()[0]
print(f"Listed companies in edinet_master: {listed_companies}")

conn.close()
```

**Decision Tree**:
- If ZIP files < expected → Go to Phase 2 (Download)
- If extracted dirs < ZIP files → Go to Phase 3 (Extract)
- If database records < extracted CSVs → Go to Phase 4 (Import)
- If all complete → Skip to Phase 5 (Verify)

---

### Phase 2: DOWNLOAD MISSING FILES

**Only execute if**: Status check shows missing ZIP files

**Script**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\downloaders\claude_2025-10-26_edinet_final_downloader.py`

**Configuration Check**:
```python
# Verify configuration before running
CODE_LIST_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv"
DOWNLOAD_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip"

# Check if code list exists
if not os.path.exists(CODE_LIST_FILE):
    print("⚠ Code list file not found!")
    print(f"Expected: {CODE_LIST_FILE}")
    # Create or locate code list
```

**Execution**:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\downloaders"
python claude_2025-10-26_edinet_final_downloader.py
```

**What it does**:
- Opens Chrome browser (visible mode for monitoring)
- Reads securities codes from code_2025-10-26.csv
- For each code:
  - Navigates to EDINET search page
  - Enters securities code
  - Searches for 有価証券報告書
  - Downloads CSV/XBRL ZIP file
  - Renames to: `{code}_{edinet_code}_yuho_{year}-{month}.zip`
  - Moves to edinet_downloads/zip/

**Expected Output**:
- New ZIP files in edinet_downloads/zip/
- Progress messages showing downloads
- Success/failure statistics

**Important Notes**:
- **Browser visible**: You can monitor progress
- **Rate limiting**: EDINET may throttle requests
- **Manual intervention**: May need CAPTCHA solving
- **Continuous**: New files download every ~1 minute
- **Can interrupt**: Safe to stop and resume later

---

### Phase 3: EXTRACT ZIP FILES

**Only execute if**: Status check shows unextracted ZIP files

**Script**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_unzip_edinet_files.py`

**Execution**:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python claude_2025-10-27_unzip_edinet_files.py
```

**What it does**:
- Scans edinet_downloads/zip/ for all ZIP files
- Checks edinet_downloads/unzip/ for already extracted directories
- **Smart duplicate detection**: Only extracts new files
- Creates directory structure: `unzip/{base_name}/XBRL_TO_CSV/`
- Extracts CSV files from each ZIP

**Expected Output**:
```
================================================================================
EDINET ZIP File Extractor
================================================================================
Started at: 2025-10-27 XX:XX:XX

Total ZIP files: 2,237
Already extracted: 2,207
Need to extract: 30

Starting extraction...
[1/30] 1377_E00006_yuho_2025-08 (128.1 KB)... ✓ (1 files)
[2/30] 1379_E00008_yuho_2025-06 (111.9 KB)... ✓ (1 files)
...

================================================================================
SUMMARY
================================================================================
Successfully extracted: 30
Failed: 0
Total files extracted: 30

✓ Completed at: 2025-10-27 XX:XX:XX
```

**Important Notes**:
- **Idempotent**: Can run multiple times safely
- **Incremental**: Only processes new files
- **Fast**: ~0.7 seconds per file
- **No network required**: Works offline

**Output Structure**:
```
edinet_downloads/unzip/
└── {code}_{edinet_code}_yuho_{year}-{month}/
    └── XBRL_TO_CSV/
        ├── jpaud-aai-cc-001_*.csv        (Audit certification)
        ├── jpaud-aar-cn-001_*.csv        (Audit results)
        └── jpcrp030000-asr-001_*.csv     ⭐ LARGEST - Main financial data
```

---

### Phase 4: IMPORT TO DATABASE

**Only execute if**: Status check shows unimported CSV files

**Script**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-20_universal_edinet_csv_importer.py`

**Pre-requisites Check**:
```python
# 1. Check PostgreSQL is running
import subprocess
result = subprocess.run(['docker', 'ps'], capture_output=True, text=True)
if 'edinet_postgres' in result.stdout:
    print("✓ PostgreSQL container is running")
else:
    print("⚠ PostgreSQL container is NOT running!")
    print("Start with:")
    print('cd "G:\\OneDrive - ジェイ・フェニックス・リサーチ株式会社\\ドキュメント\\edinet\\postgreSQL"')
    print("docker-compose -f claude_2025-01-13_docker-compose.yml up -d")
```

**Execution**:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers"
python claude_2025-10-20_universal_edinet_csv_importer.py
```

**Interactive Process**:
1. Script will prompt for CSV file path(s)
2. Provide path to largest CSV files (jpcrp030000-asr-001_*.csv)
3. Script auto-extracts:
   - EDINET code from filename
   - Company name (Japanese & English)
   - Securities code
   - Fiscal year and submission date
4. Creates/updates database tables
5. Imports ~1,500 financial records per file

**What gets imported**:

**Table: edinet.companies**
- EDINET code (primary key)
- Company name (Japanese)
- Company name (English)
- Securities code (4-digit)
- Created/updated timestamps

**Table: edinet.financial_reports**
- Report ID
- EDINET code (foreign key)
- Fiscal year end
- Submission date
- All financial data (~1,500 records per company)
- Financial metrics (revenue, profit, assets, etc.)

**Expected Output**:
```
✓ Connected to PostgreSQL database: edinet
✓ Company: 株式会社サンプル (SAMPLE CO., LTD.)
✓ Securities Code: 1234
✓ EDINET Code: E12345
✓ Records imported: 1,493
✓ Import completed successfully
```

**Important Notes**:
- **Target CSV**: Always import jpcrp030000-asr-001_*.csv (LARGEST files)
- **Auto-extraction**: Company info extracted automatically
- **Duplicate handling**: Updates existing records
- **Batch processing**: Can import multiple files at once

---

### Phase 5: VERIFY AND REPORT

**Always execute**: After any phase completion

**Verification Script**:
```python
#!/usr/bin/env python3
# Quick verification script
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="edinet",
    user="postgres",
    password="SecurePassword123!"
)
cursor = conn.cursor()

print("=" * 80)
print("EDINET DATABASE STATUS REPORT")
print("=" * 80)

# 1. Companies
cursor.execute("SELECT COUNT(*) FROM edinet.companies")
companies_count = cursor.fetchone()[0]
print(f"\n📊 Companies: {companies_count}")

cursor.execute("""
    SELECT edinet_code, company_name, securities_code
    FROM edinet.companies
    ORDER BY updated_at DESC
    LIMIT 5
""")
print("\nRecent companies:")
for row in cursor.fetchall():
    print(f"  - {row[1]} ({row[2]}) [{row[0]}]")

# 2. Financial Reports
cursor.execute("SELECT COUNT(*) FROM edinet.financial_reports")
reports_count = cursor.fetchone()[0]
print(f"\n📈 Financial Reports: {reports_count}")

cursor.execute("""
    SELECT fiscal_year_end, COUNT(*) as count
    FROM edinet.financial_reports
    GROUP BY fiscal_year_end
    ORDER BY fiscal_year_end DESC
    LIMIT 5
""")
print("\nReports by fiscal year:")
for row in cursor.fetchall():
    print(f"  - {row[0]}: {row[1]} reports")

# 3. EDINET Master
cursor.execute("SELECT COUNT(*) FROM edinet.edinet_master")
master_count = cursor.fetchone()[0]
print(f"\n🏢 EDINET Master Records: {master_count}")

cursor.execute("""
    SELECT COUNT(*)
    FROM edinet.edinet_master
    WHERE listing_status LIKE '%上場%'
""")
listed_count = cursor.fetchone()[0]
print(f"   Listed companies: {listed_count}")

# 4. History Tracking
cursor.execute("SELECT COUNT(*) FROM edinet.edinet_master_history")
history_count = cursor.fetchone()[0]
print(f"\n📜 History Records: {history_count}")

cursor.execute("""
    SELECT change_type, COUNT(*)
    FROM edinet.edinet_master_history
    GROUP BY change_type
""")
print("\nChanges by type:")
for row in cursor.fetchall():
    print(f"  - {row[0]}: {row[1]}")

print("\n" + "=" * 80)
print("✓ Verification Complete")
print("=" * 80)

conn.close()
```

**Save and execute**:
```bash
# Save above as verify_status.py
python verify_status.py
```

---

## 📋 COMPLETE EXECUTION CHECKLIST

### Pre-Flight Checks
- [ ] PostgreSQL Docker container is running
- [ ] Code list file exists: `edinet_downloads/code_2025-10-26.csv`
- [ ] Download directory exists: `edinet_downloads/zip/`
- [ ] Extract directory exists: `edinet_downloads/unzip/`
- [ ] Chrome browser is installed (for Selenium)
- [ ] Internet connection is stable

### Execution Order
1. [ ] **Phase 1**: Run status check
2. [ ] **Phase 2**: Download missing files (if needed)
3. [ ] **Phase 3**: Extract new ZIP files (if needed)
4. [ ] **Phase 4**: Import CSV to database (if needed)
5. [ ] **Phase 5**: Verify and generate report

### Post-Execution Checks
- [ ] No errors in any phase
- [ ] Database record count matches expectations
- [ ] All ZIP files extracted
- [ ] All CSV files imported
- [ ] Verification report shows correct numbers

---

## 🎯 GOAL TRACKING

**Target**: ALL 3,000+ companies financial data (NOT just 121 or 595!)
**CRITICAL**: User demands ALL companies be imported from ALL extracted CSV files

**Current Status** (Check before starting):
```sql
-- Check current progress
SELECT COUNT(DISTINCT edinet_code) as unique_companies
FROM edinet.financial_reports;

-- Target companies
-- Expected: 123 total (2 existing + 121 new)
```

**Progress Formula**:
```
Progress = (Current Companies / Target Companies) * 100
         = (X / 123) * 100
```

---

## 🔧 KEY FILE LOCATIONS

### Scripts

**Download**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\downloaders\claude_2025-10-26_edinet_final_downloader.py
```

**Extract**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_unzip_edinet_files.py
```

**Import**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-20_universal_edinet_csv_importer.py
```

**Update Master**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\database\claude_2025-10-24_update_edinet_master.py
```

### Data Directories

**Downloaded ZIPs**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip\
```

**Extracted CSVs**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip\
```

**Code List**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\code_2025-10-26.csv
```

### Documentation

**System Overview**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_EDINET_DOWNLOAD_SYSTEM_SUMMARY.md
```

**Extraction Guide**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_EDINET_ZIP_EXTRACTION_GUIDE.md
```

**Import Files List**:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_CSV_IMPORT_SOURCE_FILES_LIST.md
```

---

## 🚨 COMMON ISSUES AND SOLUTIONS

### Issue 1: PostgreSQL Not Running
**Symptom**: "Connection refused" or "could not connect to server"
**Solution**:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL"
docker-compose -f claude_2025-01-13_docker-compose.yml up -d
```

### Issue 2: Download Fails
**Symptom**: Selenium errors or browser doesn't open
**Solution**:
1. Check Chrome browser is installed
2. Check ChromeDriver version matches Chrome version
3. Check internet connection
4. Try running download script in visible mode (not headless)

### Issue 3: Extraction Fails
**Symptom**: "ZIP file corrupted" or "extraction failed"
**Solution**:
1. Check ZIP file integrity: `unzip -t file.zip`
2. Re-download corrupted files
3. Check disk space

### Issue 4: Import Fails
**Symptom**: "Table does not exist" or "column mismatch"
**Solution**:
1. Run database schema creation first
2. Check PostgreSQL logs
3. Verify CSV file structure
4. Check database permissions

### Issue 5: Duplicate Records
**Symptom**: Same company imported multiple times
**Solution**:
- Database handles duplicates with UPSERT
- Check edinet_code uniqueness constraint
- Review import logs for warnings

---

## 📊 PERFORMANCE METRICS

### Expected Timings

**Download**: Variable (depends on EDINET server)
- Single file: 30-60 seconds
- 121 files: 1-2 hours (with delays)

**Extract**: Fast
- Single file: ~0.7 seconds
- 121 files: ~1.5 minutes

**Import**: Moderate
- Single file: 10-30 seconds (~1,500 records)
- 121 files: 20-60 minutes

**Total End-to-End**: 2-4 hours (mostly download time)

### Resource Requirements

**Disk Space**:
- ZIP files: ~100-200 MB (121 files)
- Extracted CSVs: ~300-600 MB
- Database: ~500-1000 MB
- **Total**: ~1-2 GB

**Memory**:
- Download (Selenium): ~500 MB
- Extract: ~100 MB
- Import: ~200 MB
- PostgreSQL: ~500 MB

**Network**:
- Download: ~100-200 MB
- No network needed for extract/import

---

## 🔄 MAINTENANCE AND UPDATES

### Regular Tasks

**Daily**: (If continuous downloads)
1. Run extraction script for new ZIP files
2. Import new CSV files
3. Quick verification

**Weekly**:
1. Update edinet_master table
2. Backup database
3. Clean up old logs

**Monthly**:
1. Full system verification
2. Archive old data
3. Update documentation

### Update EDINET Master

**Script**: `claude_2025-10-24_update_edinet_master.py`

**Execution**:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\database"
python claude_2025-10-24_update_edinet_master.py
```

**What it does**:
- Downloads latest EDINET code list from EDINET website
- Compares with current edinet_master table
- Updates changed records
- Tracks all changes in edinet_master_history table
- Shows statistics

**Automatic History Tracking**:
- All changes automatically recorded
- Trigger: `track_edinet_master_changes()`
- History table: `edinet_master_history`
- View current listed companies: `v_current_listed_companies`

---

## 🎓 UNDERSTANDING THE SYSTEM

### Database Schema

**⚠️ ACTUAL DATABASE STRUCTURE DISCOVERED (Updated: 2025-10-27)**

The database has TWO schemas with different tables:

**PUBLIC SCHEMA** (Company Master Data):
- **public.edinet_master**: 9,087 records (Master company list from EDINET)
- **public.edinet_master_history**: 0 records (Current history table)
- **public.edinet_master_history_old_20251026**: 9,087 records (Old history backup)
- **public.document_metadata**: 0 records (Document metadata storage)
- **public.import_history**: 10,063 records (Import history log)

**EDINET SCHEMA** (DELETED ON 2025-10-29):
- ❌ **SCHEMA DELETED** - All tables removed including:
  - ~~edinet.target_companies~~ - DELETED
  - ~~edinet.financial_data~~ - DELETED (had 920,322 records from 595 companies)
  - ~~edinet.import_log~~ - DELETED
  - ~~edinet.financial_reports_view~~ - DELETED

**CURRENT STATUS (as of 2025-10-29 17:41 JST - IMPORT IN PROGRESS)**:
- 🚀 **IMPORT RUNNING**: Currently importing ALL 4,379 CSV files!
- ✅ **Script Fixed**: `claude_2025-10-28_fixed_csv_import.py` working correctly
- ✅ **Progress**: Processing ~2-3 companies per second
- ✅ **Each company**: Successfully importing 10-17 financial records
- ✅ **No errors**: All imports succeeding with proper EDINET codes
- ✅ **4,379 CSV files** being processed from edinet_downloads/unzip/
- ✅ **9,087 companies** in EDINET master list

**IMPORTANT NOTES**:
1. The original plan expected `edinet.companies` and `edinet.financial_reports` tables
2. **ACTUAL tables are**: `edinet.target_companies` and `edinet.financial_data`
3. **EDINET master** is in PUBLIC schema, not EDINET schema
4. Use `edinet.financial_data` for financial records (NOT financial_reports)
5. Use `public.edinet_master` for company master data

### File Naming Conventions

**ZIP files**:
```
{security_code}_{edinet_code}_yuho_{year}-{month}.zip
Example: 2164_E12345_yuho_2025-03.zip
```

**CSV files**:
```
jpcrp030000-asr-001_{edinet_code}-000_{fiscal_year_end}_01_{submission_date}.csv
Example: jpcrp030000-asr-001_E12345-000_2025-03-31_01_2025-06-24.csv
```

### CSV File Types

**jpcrp030000-asr-001** ⭐ LARGEST
- Main financial data
- ~1,500 records per file
- Target for import

**jpaud-aai-cc-001**
- Audit certification data
- Smaller, supplementary

**jpaud-aar-cn-001**
- Audit results
- Smaller, supplementary

---

## 📞 QUICK COMMAND REFERENCE

### Status Check
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
ls edinet_downloads/zip/*.zip | wc -l         # Count ZIP files
ls edinet_downloads/unzip/ | wc -l            # Count extracted dirs
```

### Download
```bash
cd EDINET/downloaders
python claude_2025-10-26_edinet_final_downloader.py
```

### Extract
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python claude_2025-10-27_unzip_edinet_files.py
```

### Import
```bash
cd EDINET/importers
python claude_2025-10-20_universal_edinet_csv_importer.py
```

### Verify
```bash
psql -h localhost -p 5432 -U postgres -d edinet -c "SELECT COUNT(*) FROM companies;"
psql -h localhost -p 5432 -U postgres -d edinet -c "SELECT COUNT(*) FROM financial_reports;"
```

---

## ✅ SUCCESS CRITERIA

### Phase Completion

**Download Complete**:
- All expected ZIP files present in edinet_downloads/zip/
- No download errors in logs
- File sizes reasonable (50-500 KB each)

**Extract Complete**:
- Each ZIP has corresponding directory in unzip/
- Each directory contains XBRL_TO_CSV/ folder
- CSV files present in each XBRL_TO_CSV/

**Import Complete**:
- Database companies count = expected count
- Financial reports count = companies × ~1,500
- No import errors in logs
- All companies have Japanese and English names

**Overall Success**:
- 123 companies in database (2 existing + 121 new)
- ~184,500 financial records (123 × 1,500)
- No errors in any phase
- Verification report passes all checks

---

## 🎯 EXECUTION COMMAND FOR CLAUDE

**When you say**: "Please execute claude_2025-10-27_EDINET_MASTER_EXECUTION_PLAN.md"

**I will do**:

1. **Phase 1: Status Check**
   - Count ZIP files, extracted directories, database records
   - Determine what work needs to be done
   - Report current status

2. **Phase 2-4: Execute Required Phases**
   - Skip completed work (smart redundancy avoidance)
   - Only execute phases with missing work
   - Monitor progress and report issues

3. **Phase 5: Verification**
   - Generate comprehensive status report
   - Verify data integrity
   - Report completion status

4. **Final Report**
   - Summary of all actions taken
   - Current status vs. target
   - Next steps recommendations

**No redundant work will be performed** - all phases include smart status checking to skip already-completed work.

---

**Last Updated**: 2025-10-27
**Version**: 1.0
**Status**: Ready for Execution ✅

**THIS DOCUMENT CONTAINS EVERYTHING NEEDED FOR COMPLETE EDINET DATABASE UPDATES**
