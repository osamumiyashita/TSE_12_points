# EDINET Data Import Instructions - Quick Reference Guide

## 🚀 Quick Import Commands

### Single File Import
Just tell me:
```
Please import this EDINET file into the database:
C:\Users\宮下修\Downloads\Csv_Search_20251020_065322\XBRL_TO_CSV\jpcrp030000-asr-001_E27615-000_2025-03-31_01_2025-06-24.csv
```

### Multiple Files Import
Just tell me:
```
Please import these EDINET files:
1. C:\Downloads\file1.csv
2. C:\Downloads\file2.csv
3. C:\Downloads\file3.csv
```

### Import All Files in a Folder
Just tell me:
```
Please import all EDINET CSV files from:
C:\Users\宮下修\Downloads\Csv_Search_20251020_065322\XBRL_TO_CSV\
```

## 📝 What I Will Do Automatically

When you provide the file path(s), I will:

1. **Run the Universal Importer** (`claude_2025-10-20_universal_edinet_csv_importer.py`)
2. **Extract automatically from each file:**
   - EDINET code (from filename)
   - Company name (Japanese & English)
   - Securities code (4-digit format)
   - Fiscal year and submission date
   - All financial data (~1,500 records per file)

3. **Handle everything intelligently:**
   - Create database tables if needed
   - Register new companies with proper names
   - Update existing companies if needed
   - Import all financial records
   - Show progress and verification

## 🎯 Simple Examples

### Example 1: Quick Single File
```
You: "Import C:\Downloads\jpcrp030000-asr-001_E12345-000_2025-03-31_01_2025-06-24.csv"

Me: [Runs import and shows results]
✓ Company: 株式会社サンプル (SAMPLE CO., LTD.)
✓ Securities Code: 1234
✓ Records imported: 1,493
```

### Example 2: Multiple Companies
```
You: "Import all CSV files from C:\EDINET_Downloads\"

Me: [Processes all files]
✓ Imported 5 companies
✓ Total records: 7,465
✓ Companies added:
  - トヨタ自動車 (7203)
  - ソニーグループ (6758)
  - 任天堂 (7974)
  ...
```

### Example 3: Replace Existing Data
```
You: "Import this file and replace existing data if any:
      C:\new_data\jpcrp030000-asr-001_E27615-000_2026-03-31_01_2026-06-24.csv"

Me: [Asks for confirmation if data exists, then replaces]
```

## 🔧 Prerequisites (Already Set Up)

✅ **Database**: PostgreSQL running in Docker (edinet_postgres)
✅ **Script**: Universal importer at `claude_2025-10-20_universal_edinet_csv_importer.py`
✅ **Auto-extraction**: Company names and securities codes extracted automatically

## 📊 What Gets Imported

From each EDINET CSV file:
- **Company Information**
  - EDINET code
  - Company name (Japanese/English)
  - Securities code (4-digit)

- **Financial Data** (~1,500 records)
  - Revenue/Sales (売上高)
  - Profit/Loss (利益/損失)
  - Assets (資産)
  - All XBRL elements

## 💡 Pro Tips

### Check Import Status
```
You: "Show me what companies are in the database"
```

### Verify Specific Company
```
You: "Check if E27615 is imported"
```

### Update Company Info
```
You: "Update the securities code for E27615 to 3185"
```

### Delete and Re-import
```
You: "Delete all data for E27615 and import this new file: [path]"
```

## 🎬 Quick Start Example

**You say:**
```
Import this EDINET file:
C:\Users\宮下修\Downloads\jpcrp030000-asr-001_E99999-000_2025-03-31_01_2025-06-24.csv
```

**I will respond with:**
```
Running EDINET Universal Importer...

============================================================
Processing: jpcrp030000-asr-001_E99999-000_2025-03-31_01_2025-06-24.csv
============================================================
📊 File Information:
  EDINET Code: E99999
  Fiscal Year End: 2025-03-31
  Submission Date: 2025-06-24

  ℹ Adding new company: 新会社株式会社
  📊 Securities Code: 9999
  ✓ Added 新会社株式会社 (NEW COMPANY CO., LTD.) to companies table

📥 Importing data in batches...
  Progress: 1493/1493 rows (100.0%)

✅ Import Summary:
  • Records imported: 1,493

📈 Verification Results:
  Total records in database: 1,493

✅ Import completed successfully!
```

## 🚨 Common Scenarios

### Scenario: Import Failed
```
You: "The import failed, what should I do?"
Me: I'll check if:
     - PostgreSQL container is running
     - File path is correct
     - File format is valid EDINET CSV
```

### Scenario: Wrong Company Name
```
You: "The company name is wrong for E12345"
Me: I'll update it in the database
```

### Scenario: Batch Import
```
You: "I have 50 EDINET files to import"
Me: Just give me the folder path, I'll import all of them
```

## 📌 Remember

- **Just provide the path** - I'll handle everything else
- **Multiple files are OK** - List them or give folder path
- **Updates are automatic** - Company info extracted from files
- **No manual setup needed** - Everything is automated

## 🔄 Quick Commands Summary

| What You Want | What You Say |
|--------------|--------------|
| Import one file | "Import [file path]" |
| Import many files | "Import these files: [list paths]" |
| Import folder | "Import all CSV files from [folder path]" |
| Check status | "Show database status" |
| Update company | "Update [EDINET code] with [new info]" |
| Delete & reimport | "Replace data for [EDINET code] with [file]" |

---

**That's it! Just tell me the file path and I'll do the rest!** 🎯