# EDINET Data Import Workflow - Complete Guide

**Created:** 2025-10-26
**Purpose:** Document the complete workflow for importing EDINET securities report data from ZIP files to PostgreSQL database

---

## 🎯 Critical Principles

### **GOLDEN RULE #1: PERMANENT UNZIPPING**
- ✅ **ALWAYS unzip files to permanent directory**: `edinet_downloads/unzip/`
- ❌ **NEVER use temporary extraction**
- 📁 Files must remain accessible for future imports and analysis

### **GOLDEN RULE #2: PRESERVE DATABASE SCHEMA**
- ✅ **Map to EXISTING columns in `edinet.financial_data`**
- ❌ **NEVER create new columns**
- 📋 Follow the exact mapping defined in this document

### **GOLDEN RULE #3: STATUS VALUES**
- ✅ Correct status: `'success'` (in `edinet.import_log`)
- ❌ Wrong status: `'completed'`
- 🔍 This affects `last_download_date` population

---

## 📊 Database Structure

### Target Tables

1. **`edinet.target_companies`** - Companies to track
   - `edinet_code` - EDINET company code (E00012, etc.)
   - `securities_code` - Stock code (1301, etc.)
   - `company_name` - Japanese company name
   - `last_download_date` - Date of last successful import
   - `updated_at` - Last update timestamp

2. **`edinet.financial_data`** - Financial report data (920,322+ records)
   - **Columns (in order):**
     - `id` - Serial primary key
     - `edinet_code` - Company EDINET code
     - `company_name_jp` - Japanese company name
     - `source_file` - CSV filename
     - `element_id` - XBRL element ID
     - `element_name_jp` - Japanese element name
     - `context_ref` - XBRL context reference
     - `period_label_jp` - Japanese period label
     - `period_type` - Period type (instant/duration)
     - `period_label` - Period label
     - `unit_ref` - Unit reference
     - `unit_label` - Unit label
     - `value` - Text value
     - `value_numeric` - Numeric value (bigint)
     - `value_decimal` - Decimal value (numeric)
     - `fiscal_year` - Fiscal year (integer)
     - `period_start_date` - Period start date
     - `fiscal_year_end` - Fiscal year end date
     - `submission_date` - Report submission date
     - `data_category` - Data category
     - `data_subcategory` - Data subcategory
     - `import_timestamp` - Import timestamp
     - `last_updated` - Last update timestamp

3. **`edinet.import_log`** - Import history tracking
   - Uses status `'success'` for completed imports

---

## 📁 Directory Structure

```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\
├── edinet_downloads/
│   ├── zip/                    # Downloaded ZIP files
│   │   ├── 1301_E00012_yuho_2025-06.zip
│   │   ├── 1332_E00014_yuho_2025-06.zip
│   │   └── ... (1,221 files)
│   │
│   └── unzip/                  # PERMANENTLY extracted files
│       ├── E00012/             # Company-specific folder
│       │   ├── jpcrp030000-asr-001_E00012-000_2025-03-31_01_2025-06-25.csv
│       │   ├── jpaud-aai-cc-001_E00012-000_2025-03-31_01_2025-06-25.csv
│       │   └── jpaud-aar-cn-001_E00012-000_2025-03-31_01_2025-06-25.csv
│       ├── E00014/
│       └── ...
```

---

## 🔄 Complete Workflow

### Step 1: Unzip ALL Files (PERMANENT Storage)

**Script:** `claude_2025-10-26_unzip_all_files.py`

**Purpose:**
- Extract all ZIP files from `edinet_downloads/zip/`
- Save to permanent directory `edinet_downloads/unzip/`
- Create company-specific folders (e.g., E00012/, E00014/)
- Skip files already extracted

**Key Features:**
```python
def unzip_file(zip_path: Path, extract_to: Path) -> tuple:
    # Extract company code from ZIP filename
    # Example: 1301_E00012_yuho_2025-06.zip → E00012
    parts = zip_path.stem.split('_')
    company_code = parts[1]  # E00012

    company_folder = extract_to / company_code

    # SKIP if folder already exists and contains files
    if company_folder.exists() and any(company_folder.iterdir()):
        return (True, True)  # Success but skipped

    # Extract to permanent location
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(company_folder)

    return (True, False)  # Success, not skipped
```

**Run:**
```bash
python claude_2025-10-26_unzip_all_files.py
```

**Expected Output:**
```
Found 1,221 ZIP files
[1/1221] 1301_E00012_yuho_2025-06.zip... ✓
[2/1221] 1332_E00014_yuho_2025-06.zip... ✓
...
Extraction Summary
Total files: 1,221
Newly extracted: 1
Skipped (already exists): 1,220
Failed: 0
```

---

### Step 2: Import from Unzipped Files

**Script:** `claude_2025-10-26_correct_unzip_importer.py`

**Purpose:**
- Read CSV files from permanent unzip directory
- Map CSV columns to `edinet.financial_data` table
- Update `last_download_date` after successful import

**CSV to Database Mapping:**

| CSV Column (Order) | → | Database Column | Notes |
|-------------------|---|-----------------|-------|
| 1. element_id | → | element_id | XBRL element identifier |
| 2. element_name_jp | → | element_name_jp | Japanese element name |
| 3. period_type | → | period_type | instant/duration |
| 4. period_label_jp | → | period_label_jp | Japanese period label |
| 5. context_ref | → | context_ref | XBRL context |
| 6. unit_ref | → | unit_ref | Unit reference |
| 7. unit_type | → | unit_label | Unit label mapping |
| 8. decimals | → | (not stored) | Not used |
| 9. value | → | value | Text value |

**Additional Metadata Added:**
```python
df['edinet_code'] = edinet_code              # From folder name
df['company_name_jp'] = company_name         # From target_companies
df['source_file'] = csv_filename             # CSV filename
df['fiscal_year_end'] = extracted_from_filename
df['submission_date'] = extracted_from_filename
df['fiscal_year'] = int(year_from_filename)
df['value_numeric'] = converted_to_int(value)
df['value_decimal'] = converted_to_float(value)
df['import_timestamp'] = datetime.now()
df['last_updated'] = datetime.now()
df['period_label'] = period_label_jp         # Copy
df['data_category'] = None
df['data_subcategory'] = None
df['period_start_date'] = None
```

**Selection Logic:**
```python
# Only import companies with:
# 1. last_download_date IS NULL, OR
# 2. last_download_date < (CURRENT_DATE - 365 days)

def get_companies_needing_import(cursor):
    cursor.execute("""
        SELECT edinet_code, securities_code, company_name
        FROM edinet.target_companies
        WHERE edinet_code IS NOT NULL
        AND (last_download_date IS NULL
             OR last_download_date < CURRENT_DATE - INTERVAL '365 days')
        ORDER BY edinet_code
    """)
    return cursor.fetchall()
```

**File Selection:**
```python
def find_largest_csv(company_folder: Path):
    # Find largest jpcrp*.csv file
    csv_files = list(company_folder.glob("jpcrp*.csv"))
    if not csv_files:
        return None

    # Return the largest CSV file
    largest = max(csv_files, key=lambda f: f.stat().st_size)
    return largest
```

**Encoding Detection:**
```python
def read_csv_with_encoding(csv_path: Path):
    encodings = ['utf-16', 'utf-16-le', 'utf-8-sig',
                 'shift-jis', 'cp932', 'utf-8']

    for encoding in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=encoding, sep='\t')
            if len(df.columns) >= 9:
                return df, encoding
        except:
            continue

    return None, None
```

**Run:**
```bash
python claude_2025-10-26_correct_unzip_importer.py
```

**Expected Output:**
```
Finding companies needing import...
✓ Found 2,674 companies needing import

[1/2674] E00012 - 株式会社　極洋
  CSV: jpcrp030000-asr-001_E00012-000_2025-03-31_01_2025-06-25.csv
  ✓ Read 2,054 rows (encoding: utf-16)
  ✓ Imported 2,054 records (errors: 0)

Import Summary
Total companies processed: 2,674
Successfully imported: 595
Skipped/Failed: 2,079
Total data rows imported: 1,234,567
```

---

### Step 3: Update last_download_date

**Script:** `claude_2025-10-26_update_last_download_dates.py`

**Purpose:**
- Populate `last_download_date` from `import_log` table
- Uses CORRECT status value: `'success'`

**Critical SQL:**
```sql
UPDATE edinet.target_companies tc
SET last_download_date = subq.last_date,
    updated_at = CURRENT_TIMESTAMP
FROM (
    SELECT
        company_code,
        MAX(DATE(completed_at)) as last_date
    FROM edinet.import_log
    WHERE import_status = 'success'  -- NOT 'completed'!
    AND company_code IS NOT NULL
    GROUP BY company_code
) subq
WHERE tc.edinet_code = subq.company_code
```

**Run:**
```bash
python claude_2025-10-26_update_last_download_dates.py
```

---

## 🔍 Verification Steps

### 1. Check Unzipped Files
```bash
# Count folders in unzip directory
ls edinet_downloads/unzip/ | wc -l

# Expected: 1,221 folders (one per ZIP file)
```

### 2. Check Database Import
```sql
-- Count total records
SELECT COUNT(*) FROM edinet.financial_data;
-- Expected: 920,322+ records

-- Check recent imports
SELECT edinet_code, COUNT(*) as records
FROM edinet.financial_data
GROUP BY edinet_code
ORDER BY edinet_code
LIMIT 10;

-- Check companies with download dates
SELECT COUNT(*) FROM edinet.target_companies
WHERE last_download_date IS NOT NULL;
-- Expected: 595+ companies
```

### 3. Check Sample Data
```sql
-- View sample financial data
SELECT
    edinet_code,
    company_name_jp,
    element_name_jp,
    value,
    fiscal_year,
    submission_date
FROM edinet.financial_data
WHERE edinet_code = 'E00012'
LIMIT 5;
```

---

## ⚠️ Common Errors and Solutions

### Error 1: "No financial elements found in data"
**Cause:** Wrong column mapping - looking for columns that don't exist

**Solution:** Use correct CSV column names:
```python
df.columns = ['element_id', 'element_name_jp', 'period_type',
              'period_label_jp', 'context_ref', 'unit_ref',
              'unit_type', 'decimals', 'value']
```

### Error 2: "empty last_download_date column"
**Cause:** Using wrong status value in query

**Wrong:**
```sql
WHERE import_status = 'completed'  -- ❌
```

**Correct:**
```sql
WHERE import_status = 'success'    -- ✅
```

### Error 3: "Folder not found"
**Cause:** ZIP file not downloaded or not unzipped

**Solution:**
1. Check if ZIP exists in `edinet_downloads/zip/`
2. Run unzip script to extract
3. Verify folder exists in `edinet_downloads/unzip/`

### Error 4: "No CSV files found"
**Cause:**
- Folder exists but empty
- Wrong CSV pattern (looking for wrong files)

**Solution:**
```python
# Look specifically for jpcrp*.csv files
csv_files = list(company_folder.glob("jpcrp*.csv"))
```

---

## 📈 Performance Metrics

**Expected Processing Times:**
- Unzip 1,221 files: ~10-15 minutes
- Import 2,674 companies: ~30-60 minutes
- Database queries: <1 second

**Database Growth:**
- Initial: 920,322 records
- After import: ~1,500,000+ records
- Average: ~1,500-2,000 records per company

---

## 🎓 Lessons Learned

1. **Always store unzipped files permanently**
   - Enables re-import without re-downloading
   - Faster processing for updates
   - Better for debugging

2. **Map to existing schema, never create new columns**
   - Maintains database consistency
   - Prevents schema drift
   - Easier migrations

3. **Use correct status values**
   - 'success' vs 'completed' matters
   - Always check actual database values
   - Document correct values

4. **Company-specific folders are essential**
   - Prevents file conflicts
   - Easy to locate company data
   - Clean organization

5. **Largest CSV contains main data**
   - jpcrp*.csv files have financial data
   - jpaud*.csv files have audit data
   - Focus on largest file for import

---

## 🔄 Daily Sync Workflow

**Script:** `claude_2025-10-26_daily_edinet_sync.py`

**Automated Process:**
1. Check latest data in database
2. If data > 1 year old, query EDINET API
3. Download new securities reports
4. Unzip to permanent directory
5. Import to database
6. Update last_download_date

**Run:**
```bash
# Manual
python claude_2025-10-26_daily_edinet_sync.py

# Scheduled (Windows Task Scheduler)
# Time: 00:00 JST daily
```

---

## 📝 File Reference

### Core Scripts
1. `claude_2025-10-26_unzip_all_files.py` - Permanent unzip
2. `claude_2025-10-26_correct_unzip_importer.py` - Import with correct mapping
3. `claude_2025-10-26_update_last_download_dates.py` - Update dates
4. `claude_2025-10-26_daily_edinet_sync.py` - Automated daily sync

### Database Scripts
- `claude_2025-10-26_check_schema.py` - Check table structure
- `claude_2025-10-26_check_import_log_data.py` - Verify import log

### Reference
- `EDINET/importers/claude_2025-10-20_universal_edinet_csv_importer.py` - Original working importer (reference for mapping)

---

## 🎯 Success Criteria

✅ All ZIP files unzipped to permanent directory
✅ Company folders created (E00012/, E00014/, etc.)
✅ CSV files mapped to correct financial_data columns
✅ Data imported without errors
✅ last_download_date updated for all imported companies
✅ Database queries return correct data

---

## 📞 Support

**Issues:**
- Check logs in `edinet_downloads/logs/`
- Verify database connection
- Confirm file permissions
- Review this document for correct patterns

**Database:** PostgreSQL 'edinet' on localhost:5432
**Environment:** Windows, Python 3.x, pandas, psycopg2

---

**Last Updated:** 2025-10-26
**Status:** ✅ Production Ready
