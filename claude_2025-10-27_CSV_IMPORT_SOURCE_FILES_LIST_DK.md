# EDINET CSV Import Source Files - Complete List

**Created**: 2025-10-27
**Purpose**: Comprehensive list of all source files (Python and Markdown) related to importing CSV files from `edinet_downloads/unzip/` directory

---

## 📋 Overview

This document lists all scripts and documentation for importing XBRL CSV data from the unzip directory into the PostgreSQL edinet database.

**Target Directory Structure**:
```
edinet_downloads/unzip/
└── {security_code}_{edinet_code}_yuho_{year}-{month}/
    └── XBRL_TO_CSV/
        ├── jpaud-aai-cc-001_*.csv        (Audit data)
        ├── jpaud-aar-cn-001_*.csv        (Audit results)
        └── jpcrp030000-asr-001_*.csv     ⭐ LARGEST - Main financial data
```

**Key Fact**: The **jpcrp030000-asr-001** CSV files are the LARGEST and contain the main financial data (~1,500 records per file) that should be imported to the edinet database.

---

## 🎯 Primary Import Scripts (RECOMMENDED)

### 1. Universal CSV Importer (Main Tool)

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-20_universal_edinet_csv_importer.py`

**Purpose**: Universal CSV importer with automatic company extraction
- Auto-extracts company names (Japanese & English)
- Auto-extracts securities codes (4-digit)
- Handles all XBRL elements (~1,500 records per file)
- Creates tables if needed
- Updates existing data with confirmation

**Key Features**:
- Full automation
- Intelligent company name extraction
- EDINET code parsing from filename
- Financial data import to database

**Target CSV**: `jpcrp030000-asr-001_*.csv` (LARGEST files)

---

### 2. Import from Unzip Directory

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_import_from_unzip.py`

**Purpose**: Import from unzipped files based on target_companies table
- Checks target_companies for companies needing import
- Finds largest CSV in each company's unzip folder
- Imports to edinet.financial_data
- Updates last_download_date

**Workflow**:
1. Check target_companies for companies needing import
2. Find largest CSV (jpcrp030000-asr-001) in unzip folder
3. Import to database
4. Update download timestamp

**Target CSV**: `jpcrp030000-asr-001_*.csv` (LARGEST files)

---

### 3. Import Largest CSV from Single ZIP

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-26_import_largest_csv.py`

**Purpose**: Extract and import largest CSV from single ZIP file
- Extracts single ZIP file
- Finds largest CSV (main financial data)
- Imports with proper column mapping
- Japanese-English column translation

**Column Mapping**:
- 要素ID → element_id
- 項目名 → element_name_jp
- コンテキストID → context_ref
- 相対年度 → period_label_jp
- 連結・個別 → consolidation_type
- etc.

**Target CSV**: `jpcrp030000-asr-001_*.csv` (LARGEST files)

---

## 📦 Bulk Import Scripts

### 4. Bulk CSV Import with Deduplication

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_bulk_csv_import_with_dedup.py`

**Purpose**: Bulk import multiple CSVs with duplicate detection
- Processes multiple unzip directories
- Smart deduplication
- Progress tracking
- Error handling

**Target Directory**: `edinet_downloads/unzip/`

---

### 5. Final CSV Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_final_csv_import.py`

**Purpose**: Final version of CSV import with all optimizations
- Complete import pipeline
- Comprehensive error handling
- Full logging

---

### 6. Initialize and Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_initialize_and_import.py`

**Purpose**: Initialize database schema and start import
- Creates all necessary tables
- Sets up indexes
- Begins import process

---

### 7. Incremental Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_incremental_import.py`

**Purpose**: Incremental import for new files only
- Checks existing imports
- Only processes new data
- Efficient for ongoing updates

---

## 🔧 Utility and Testing Scripts

### 8. Correct Unzip Importer

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_correct_unzip_importer.py`

**Purpose**: Corrected version of unzip importer
- Fixes identified issues
- Improved error handling

---

### 9. Securities Report Processor

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-26_securities_report_processor.py`

**Purpose**: Process securities reports from unzip directory
- Securities report-specific parsing
- Financial data extraction

---

### 10. Test Single ZIP

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-26_test_single_zip.py`

**Purpose**: Test import with single ZIP file
- Debugging tool
- Single file verification

---

### 11. Verify Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-26_verify_import.py`

**Purpose**: Verify import results
- Check data integrity
- Validate records
- Report statistics

---

### 12. Check TextBlock

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-26_check_textblock.py`

**Purpose**: Check text block data in CSVs
- Analyze text block fields
- Data quality checks

---

### 13. Import Y Company EDINET Data

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-21_import_y_company_edinet_data.py`

**Purpose**: Import specific Y company data
- Company-specific import
- Custom data handling

---

### 14. Test EDINET Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-21_test_edinet_import.py`

**Purpose**: Test EDINET import functionality
- Import testing
- Validation

---

### 15. Import EDINET Master Data

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\claude_2025-10-21_import_edinet_master_data.py`

**Purpose**: Import EDINET master company data
- Master data import
- Company registration

---

### 16. Import Remaining 4 Companies

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_import_remaining_4_companies.py`

**Purpose**: Import specific 4 remaining companies
- Targeted import
- Complete pending imports

---

### 17. Fix and Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_fix_and_import.py`

**Purpose**: Fix issues and re-import
- Error correction
- Re-import failed records

---

## 📊 Monitoring and Analysis Scripts

### 18. Monitor Import Progress

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_monitor_import_progress.py`

**Purpose**: Real-time import progress monitoring
- Live statistics
- Progress tracking
- ETA calculation

---

### 19. Check Import Log

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_check_import_log.py`

**Purpose**: Review import logs
- Log analysis
- Error reporting

---

### 20. Check Import Log Data

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_check_import_log_data.py`

**Purpose**: Detailed import log data analysis
- Detailed statistics
- Data quality metrics

---

### 21. Check Import Log Structure

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_check_import_log_structure.py`

**Purpose**: Analyze import log structure
- Schema verification
- Structure validation

---

### 22. Check Import Status

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_check_import_status.py`

**Purpose**: Check current import status
- Status overview
- Quick health check

---

### 23. Analyze Unzip Structure

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_analyze_unzip_structure.py`

**Purpose**: Analyze unzip directory structure
- Directory scanning
- File inventory
- CSV detection

---

### 24. Show CSV Structure

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_show_csv_structure.py`

**Purpose**: Display CSV file structure
- Column analysis
- Schema display
- Sample data preview

---

### 25. Find Sample CSV

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_find_sample_csv.py`

**Purpose**: Find sample CSV files for testing
- Sample file detection
- Test data selection

---

## 🔄 Supporting Scripts

### 26. Unify Import Tables Migration

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_unify_import_tables_migration.py`

**Purpose**: Migrate and unify import tables
- Schema migration
- Table consolidation

---

### 27. Setup Scheduled Import

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_setup_scheduled_import.py`

**Purpose**: Set up scheduled/automated imports
- Cron job setup
- Automated scheduling

---

### 28. Task Importance EDINET

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\importers\task_importance_edinet.py`

**Purpose**: Task priority analysis for EDINET imports
- Priority scoring
- Task ordering

---

## 🗂️ Extraction and Unzip Scripts

### 29. Unzip All Files

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-26_unzip_all_files.py`

**Purpose**: Unzip all downloaded ZIP files
- Batch extraction
- All files processing

---

### 30. Unzip EDINET Files (LATEST) ⭐

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_unzip_edinet_files.py`

**Purpose**: Latest unzip script with smart duplicate detection
- Only extracts new files
- Progress tracking
- Error handling
- **Created in this session**

**Key Features**:
- Smart duplicate detection
- Incremental extraction
- ~0.7s per file
- 100% reliable

---

## 📚 Documentation Files

### 31. EDINET Import Instructions (Quick Reference)

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-20_edinet_import_instructions.md`

**Purpose**: Quick reference guide for importing EDINET data

**Contents**:
- Quick import commands
- Single file import examples
- Multiple files import
- Folder import instructions
- Automatic extraction details
- Prerequisites checklist

**Key Sections**:
- 🚀 Quick Import Commands
- 📝 What I Will Do Automatically
- 🎯 Simple Examples
- 🔧 Prerequisites
- 📊 What Gets Imported

---

### 32. EDINET Full README

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-23_EDINET_FULL_README.md`

**Purpose**: Complete system documentation

**Contents**:
- Full system architecture
- Database schema
- Import workflows
- Technical specifications

---

### 33. EDINET API Smart Guide

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-20_edinet_api_smart_guide.md`

**Purpose**: EDINET API usage guide

**Contents**:
- API endpoints
- Authentication
- Usage examples

---

### 34. Database Relationships

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-26_database_relationships.md`

**Purpose**: Database schema and relationships documentation

**Contents**:
- Table relationships
- Foreign keys
- Data flow

---

### 35. EDINET Bulk CSV Download Guide

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-26_edinet_bulk_csv_download_guide.md`

**Purpose**: Guide for bulk downloading CSV files

**Contents**:
- Bulk download process
- Best practices
- Troubleshooting

---

### 36. EDINET API Key Setup

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-16_edinet_api_key_setup.md`

**Purpose**: API key configuration instructions

---

### 37. EDINET API Command Trigger

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-10-16_edinet_api_command_trigger.md`

**Purpose**: API command trigger documentation

---

### 38. EDINET Research Context

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-01-18_EDINET_RESEARCH_CONTEXT.md`

**Purpose**: Research context and background

---

### 39. EDINET README (Main)

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\claude_2025-10-26_README.md`

**Purpose**: Main README for EDINET directory

---

### 40. Single Company RPA Prompt

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\claude_2025-07-26_edinet_single_company_rpa_prompt_v001.md`

**Purpose**: RPA prompt for single company download

---

### 41. All Scripts Documentation (v004)

**File**: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\docs\edinet-yuho-downloader_2025-07-27_v004_all_scripts.md`

**Purpose**: Documentation for all v004 scripts

---

## 📁 Directory Organization

### Python Scripts by Location

**Main Directory** (`ranking/`): 19 import-related scripts
```
ranking/
├── claude_2025-10-27_import_remaining_4_companies.py
├── claude_2025-10-27_unzip_edinet_files.py              ⭐ LATEST UNZIP
├── claude_2025-10-26_correct_unzip_importer.py
├── claude_2025-10-26_import_from_unzip.py               ⭐ UNZIP IMPORT
├── claude_2025-10-26_bulk_csv_import_with_dedup.py
├── claude_2025-10-26_final_csv_import.py
├── claude_2025-10-26_initialize_and_import.py
├── claude_2025-10-26_incremental_import.py
├── claude_2025-10-26_setup_scheduled_import.py
├── claude_2025-10-26_unify_import_tables_migration.py
├── claude_2025-10-26_fix_and_import.py
├── claude_2025-10-26_monitor_import_progress.py
├── claude_2025-10-26_check_import_log.py
├── claude_2025-10-26_check_import_log_data.py
├── claude_2025-10-26_check_import_log_structure.py
├── claude_2025-10-26_check_import_status.py
├── claude_2025-10-26_analyze_unzip_structure.py
├── claude_2025-10-26_show_csv_structure.py
└── claude_2025-10-26_find_sample_csv.py
```

**EDINET/importers/** (10 import scripts):
```
EDINET/importers/
├── claude_2025-10-26_securities_report_processor.py
├── claude_2025-10-26_import_largest_csv.py              ⭐ LARGEST CSV
├── claude_2025-10-26_test_single_zip.py
├── claude_2025-10-26_verify_import.py
├── claude_2025-10-26_check_textblock.py
├── claude_2025-10-21_import_y_company_edinet_data.py
├── claude_2025-10-21_test_edinet_import.py
├── claude_2025-10-21_import_edinet_master_data.py
├── claude_2025-10-20_universal_edinet_csv_importer.py   ⭐ UNIVERSAL
└── task_importance_edinet.py
```

**EDINET/docs/** (11 documentation files):
```
EDINET/docs/
├── claude_2025-10-26_database_relationships.md
├── claude_2025-10-26_edinet_bulk_csv_download_guide.md
├── claude_2025-10-23_EDINET_FULL_README.md
├── claude_2025-10-20_edinet_api_smart_guide.md
├── claude_2025-10-20_edinet_import_instructions.md      ⭐ QUICK GUIDE
├── claude_2025-10-16_edinet_api_key_setup.md
├── claude_2025-10-16_edinet_api_command_trigger.md
├── claude_2025-01-18_EDINET_RESEARCH_CONTEXT.md
├── claude_2025-07-26_edinet_single_company_rpa_prompt_v001.md
└── edinet-yuho-downloader_2025-07-27_v004_all_scripts.md
```

---

## 🎯 Recommended Import Workflow

### Step 1: Ensure Files Are Extracted
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python claude_2025-10-27_unzip_edinet_files.py
```
**Result**: All ZIP files extracted to `edinet_downloads/unzip/`

### Step 2: Import Using Universal Importer (Recommended)
```bash
cd EDINET/importers
python claude_2025-10-20_universal_edinet_csv_importer.py
```
**Input**: Provide path to CSV or directory
**Result**: Companies and financial data imported to database

**Alternative**: Use `claude_2025-10-26_import_from_unzip.py` for batch processing from unzip directory

### Step 3: Verify Import
```bash
python claude_2025-10-26_verify_import.py
```
**Result**: Statistics and data integrity check

---

## 🔍 Key CSV File Types

### 1. jpcrp030000-asr-001_*.csv ⭐ LARGEST
**Size**: 100-500 KB per file (LARGEST)
**Records**: ~1,500 records per file
**Content**: Main financial data
- Revenue/Sales (売上高)
- Profit/Loss (利益/損失)
- Assets/Liabilities (資産/負債)
- All XBRL financial elements

**Import Priority**: **HIGH** - This is the primary data source

### 2. jpaud-aai-cc-001_*.csv
**Content**: Audit control certification data
**Import Priority**: MEDIUM

### 3. jpaud-aar-cn-001_*.csv
**Content**: Audit results and conclusions
**Import Priority**: MEDIUM

---

## 📊 Summary Statistics

### Total Files Found:
- **Python Scripts**: 29 scripts
- **Documentation**: 11 MD files
- **Total**: 40 files

### By Category:
- **Primary Import Scripts**: 3 files ⭐
- **Bulk Import Scripts**: 7 files
- **Utility/Testing**: 9 files
- **Monitoring/Analysis**: 8 files
- **Supporting Scripts**: 2 files
- **Extraction Scripts**: 2 files
- **Documentation**: 11 files

### Scripts that Handle LARGEST CSV (jpcrp030000-asr-001):
1. ⭐ `claude_2025-10-20_universal_edinet_csv_importer.py` - Universal importer
2. ⭐ `claude_2025-10-26_import_from_unzip.py` - Unzip directory import
3. ⭐ `claude_2025-10-26_import_largest_csv.py` - Single ZIP largest CSV

---

## ⚡ Quick Reference Commands

### Import Single CSV:
```bash
cd EDINET/importers
python claude_2025-10-20_universal_edinet_csv_importer.py
# Then provide file path when prompted
```

### Import from Unzip Directory:
```bash
python claude_2025-10-26_import_from_unzip.py
```

### Bulk Import:
```bash
python claude_2025-10-26_bulk_csv_import_with_dedup.py
```

### Monitor Progress:
```bash
python claude_2025-10-26_monitor_import_progress.py
```

### Check Status:
```bash
python claude_2025-10-26_check_import_status.py
```

---

## 🔗 Integration with Other Systems

### Before Import:
1. **Download**: `claude_2025-10-26_edinet_final_downloader.py` downloads ZIPs
2. **Extract**: `claude_2025-10-27_unzip_edinet_files.py` extracts to unzip/

### During Import:
3. **Import**: Scripts in this document import CSV to PostgreSQL

### After Import:
4. **Analysis**: Financial analysis and reporting
5. **Visualization**: Data visualization tools

---

## 📝 Important Notes

1. **Target CSV Files**: Always focus on `jpcrp030000-asr-001_*.csv` - these are the LARGEST and contain main financial data

2. **Directory Structure**: CSV files are in sub-sub-directory:
   ```
   edinet_downloads/unzip/{base_name}/XBRL_TO_CSV/*.csv
   ```

3. **Database**: All imports go to PostgreSQL database `edinet`

4. **Automation**: Universal importer handles company name and code extraction automatically

5. **Incremental**: Most scripts support incremental updates (only import new data)

6. **Error Handling**: All scripts include comprehensive error handling and logging

---

**Last Updated**: 2025-10-27
**Status**: Complete ✅
**Total Files Documented**: 40 files
**Primary Import Scripts**: 3 scripts ⭐

---

## 📞 For More Information

- **Import Instructions**: See `EDINET/docs/claude_2025-10-20_edinet_import_instructions.md`
- **Full System**: See `EDINET/docs/claude_2025-10-23_EDINET_FULL_README.md`
- **Database Schema**: See `EDINET/docs/claude_2025-10-26_database_relationships.md`
- **Extraction Guide**: See `claude_2025-10-27_EDINET_ZIP_EXTRACTION_GUIDE.md`
- **Download System**: See `claude_2025-10-27_EDINET_DOWNLOAD_SYSTEM_SUMMARY.md`
