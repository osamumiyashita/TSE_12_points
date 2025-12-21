# EDINET ZIP Extraction Guide

**Purpose**: Extract downloaded EDINET securities reports from ZIP format to access XBRL CSV data

**Created**: 2025-10-27

---

## 📋 Overview

This guide explains how to extract EDINET ZIP files that have been downloaded to the `edinet_downloads/zip` directory. The extraction process is fully automated and handles duplicate checking.

## 🎯 When to Use This

Run this extraction process when:
- New EDINET files have been downloaded to `edinet_downloads/zip`
- You need to process financial data from securities reports
- After running the EDINET crawler to download new reports

## 📂 Directory Structure

```
ranking/
├── edinet_downloads/
│   ├── zip/              # Downloaded ZIP files (source)
│   └── unzip/            # Extracted directories (destination)
└── claude_2025-10-27_unzip_edinet_files.py  # Extraction script
```

## 🚀 Quick Start (3 Steps)

### Step 1: Navigate to Project Directory

```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
```

### Step 2: Run Extraction Script

```bash
python claude_2025-10-27_unzip_edinet_files.py
```

### Step 3: Verify Completion

The script will display:
- Total ZIP files found
- Number already extracted
- Number to extract
- Progress updates every 50 files
- Final summary with statistics

**Example Output:**
```
================================================================================
EDINET ZIP File Extractor
================================================================================
Started at: 2025-10-27 02:27:47

Total ZIP files: 2207
Already extracted: 1848
Need to extract: 1578

Starting extraction...
[1/1578] 1377_E00006_yuho_2025-08 (128.1 KB)... ✓ (1 files)
[2/1578] 1379_E00008_yuho_2025-06 (111.9 KB)... ✓ (1 files)
...
================================================================================
SUMMARY
================================================================================
Successfully extracted: 1578
Failed: 0
Total files extracted: 1578

✓ Completed at: 2025-10-27 02:45:23
```

---

## 📊 What Gets Extracted

Each ZIP file contains XBRL data converted to CSV format.

**Before Extraction:**
```
edinet_downloads/zip/
└── 1377_E00006_yuho_2025-08.zip  (128 KB)
```

**After Extraction:**
```
edinet_downloads/unzip/
└── 1377_E00006_yuho_2025-08/
    └── XBRL_TO_CSV/
        ├── jpaud-aai-cc-001_E00006-000_2025-05-31_01_2025-08-25.csv
        ├── jpaud-aar-cn-001_E00006-000_2025-05-31_01_2025-08-25.csv
        └── jpcrp030000-asr-001_E00006-000_2025-05-31_01_2025-08-25.csv
```

**CSV Files Contain:**
- Company financial statements
- Balance sheet data
- Income statement data
- Cash flow data
- Other XBRL-based financial metrics

---

## ✨ Key Features

### 1. **Smart Duplicate Detection**
- Automatically checks which files are already extracted
- Only processes new ZIP files
- Safe to run multiple times

### 2. **Progress Tracking**
- Real-time progress display
- Updates every 50 files
- Shows file size and extraction status

### 3. **Error Handling**
- Continues even if individual files fail
- Reports errors at the end
- Tracks success/failure statistics

### 4. **Efficient Storage**
- Each ZIP extracts to its own directory
- Organized by EDINET code and date
- Easy to locate specific company data

---

## 🔧 Script Details

**Script Name**: `claude_2025-10-27_unzip_edinet_files.py`

**What It Does:**
1. Scans `edinet_downloads/zip` for all `.zip` files
2. Checks `edinet_downloads/unzip` for already extracted directories
3. Extracts only new/missing files
4. Creates directory structure: `unzip/{base_name}/XBRL_TO_CSV/`
5. Reports statistics and errors

**Key Functions:**
- `get_extracted_base_names()` - Lists already extracted files
- `get_zip_base_name()` - Gets base name from ZIP file
- `unzip_file()` - Extracts single ZIP file
- `main()` - Orchestrates entire extraction process

---

## 📝 Example Use Cases

### Use Case 1: After Fresh Download
You just downloaded 500 new reports using the EDINET crawler.

```bash
python claude_2025-10-27_unzip_edinet_files.py
# Output: Need to extract: 500
# Extracts all 500 files
```

### Use Case 2: Incremental Updates
You run the extractor again after downloading 50 more reports.

```bash
python claude_2025-10-27_unzip_edinet_files.py
# Output: Need to extract: 50
# Only extracts the 50 new files
```

### Use Case 3: Verification Run
You want to verify all files are extracted.

```bash
python claude_2025-10-27_unzip_edinet_files.py
# Output: Need to extract: 0
# ✓ All files already extracted!
```

---

## ⚠️ Troubleshooting

### Issue: Script doesn't find ZIP files

**Check:**
```bash
ls edinet_downloads/zip/*.zip | wc -l
```

**Solution:**
- Ensure you're in the correct directory
- Verify ZIP files exist in `edinet_downloads/zip`
- Check file permissions

### Issue: Extraction fails for specific file

**Symptoms:**
```
[123/500] 1234_E12345_yuho_2025-06 (100 KB)... ✗ Error: [error message]
```

**Solutions:**
1. Check if ZIP file is corrupted:
   ```bash
   unzip -t edinet_downloads/zip/1234_E12345_yuho_2025-06.zip
   ```
2. Re-download the specific file
3. Check disk space

### Issue: Permission denied

**Solution:**
```bash
# Run PowerShell as Administrator or check folder permissions
icacls "edinet_downloads" /grant Users:F /T
```

---

## 🔄 Integration with Other Scripts

This extraction is typically part of a larger workflow:

```mermaid
graph LR
    A[Download ZIP files<br/>EDINET Crawler] --> B[Extract ZIP files<br/>This Script]
    B --> C[Parse CSV data<br/>Financial Parser]
    C --> D[Store in Database<br/>PostgreSQL]
```

**Related Scripts:**
1. **Before this**: `claude_2025-10-23_edinet_crawler.py` - Downloads ZIP files
2. **This script**: `claude_2025-10-27_unzip_edinet_files.py` - Extracts to CSV
3. **After this**: Financial data parser (TBD) - Reads CSV and stores in database

---

## 📈 Performance

**Typical Extraction Speed:**
- Small files (50-100 KB): ~0.1 seconds each
- Medium files (100-200 KB): ~0.2 seconds each
- Large files (500+ KB): ~0.5-1 second each

**Example:**
- 1,578 files extracted in ~18 minutes
- Average: ~0.7 seconds per file

**Disk Space:**
- ZIP files: ~2.2 GB (2,207 files)
- Extracted files: ~6-8 GB (3,426 directories)
- Compression ratio: ~3-4x

---

## 🎓 Understanding File Names

**ZIP File Format:**
```
{doc_id}_{edinet_code}_yuho_{year}-{month}.zip
```

**Example:**
```
1377_E00006_yuho_2025-08.zip
```

**Breakdown:**
- `1377` - Document ID
- `E00006` - EDINET code (company identifier)
- `yuho` - Document type (有価証券報告書 = Securities Report)
- `2025-08` - Filing date (August 2025)

**Extracted Directory:**
```
1377_E00006_yuho_2025-08/
└── XBRL_TO_CSV/
    └── [Multiple CSV files with financial data]
```

---

## 🔐 Best Practices

### 1. **Run Before Processing**
Always extract files before attempting to parse financial data.

### 2. **Check Completion**
Verify extraction completed successfully before proceeding:
```bash
# Count ZIP files
ls edinet_downloads/zip/*.zip | wc -l

# Count extracted directories
ls edinet_downloads/unzip | wc -l

# Should be approximately equal (some ZIPs may fail)
```

### 3. **Periodic Cleanup**
If storage is limited, consider cleaning old extracted files:
```bash
# Example: Delete files older than 90 days
find edinet_downloads/unzip -type d -mtime +90 -exec rm -rf {} +
```

**⚠️ Warning**: Only delete if you've processed the data and stored it in the database!

### 4. **Backup Important Data**
Before bulk operations, backup your data:
```bash
# Backup unzip directory
tar -czf edinet_unzip_backup_$(date +%Y%m%d).tar.gz edinet_downloads/unzip
```

---

## 📚 Next Steps

After extraction is complete:

1. **Verify Data Integrity**
   ```bash
   # Check a sample extracted directory
   ls edinet_downloads/unzip/1377_E00006_yuho_2025-08/XBRL_TO_CSV/
   ```

2. **Process CSV Files**
   - Use financial data parser to read CSV files
   - Extract key metrics (revenue, profit, assets, etc.)
   - Store in PostgreSQL database

3. **Update Database**
   - Run data import scripts
   - Verify data in `financial_reports` table
   - Check for any parsing errors

---

## 📞 Support

**Script Location:**
`G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-27_unzip_edinet_files.py`

**Related Documentation:**
- EDINET Crawler Guide: `claude_2025-10-23_QUICK_START.md`
- Database Schema: `claude_2025-10-23_EDINET_FULL_README.md`
- Full System Overview: Check project README files

**For Issues:**
1. Check this guide's troubleshooting section
2. Review script output for specific error messages
3. Verify file permissions and disk space
4. Check related scripts are working correctly

---

## 📝 Change Log

| Date | Version | Changes |
|------|---------|---------|
| 2025-10-27 | 1.0 | Initial creation - Automated ZIP extraction with duplicate detection |

---

**Last Updated**: 2025-10-27
**Author**: Claude
**Status**: Active ✅
