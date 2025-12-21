# EDINET Incremental Import Guide

## Overview

This guide explains how to import new EDINET securities report data into your PostgreSQL database.

## Files Created

| File | Purpose |
|------|---------|
| `claude_2025-10-26_incremental_import.py` | Python script for incremental import |
| `claude_2025-10-26_import_new_data.bat` | Windows batch file (easiest way) |
| `claude_2025-10-26_setup_scheduled_import.py` | Setup automatic scheduled imports |

## How Incremental Import Works

The system automatically tracks which files have been processed:
- ✓ **Processed files** are saved in `edinet_downloads/claude_2025-10-26_processed_securities.json`
- ✓ **Only new files** in `edinet_downloads/zip/` will be imported
- ✓ **Already imported files** are skipped automatically
- ✓ **Failed imports** can be retried

## Usage Options

### Option 1: Manual Import (Easiest)

**When to use**: After you download new ZIP files

**How to run**:
1. Double-click: `claude_2025-10-26_import_new_data.bat`
2. Wait for completion
3. Done!

Or from command line:
```bash
python claude_2025-10-26_incremental_import.py
```

### Option 2: Scheduled Automatic Import

**When to use**: If you want automatic imports every hour/day

**Setup once**:
```bash
python claude_2025-10-26_setup_scheduled_import.py
```

**Schedule options**:
- Every 1 hour
- Every 2 hours
- Every 4 hours
- Daily at specific time
- Manual only (you trigger it)

**Manage scheduled task**:
- Open Task Scheduler (Press Win+R, type `taskschd.msc`)
- Find task: `EDINET_Incremental_Import`
- Enable/Disable/Modify as needed

### Option 3: Direct Script Execution

**Advanced users**:
```bash
python EDINET/importers/claude_2025-10-26_securities_report_processor.py
```

## Workflow Example

### Scenario: New files arrive every hour

1. **Initial Setup** (done once):
   ```bash
   # Already completed - database and schema initialized
   ```

2. **After 1 hour** - new ZIP files downloaded to `edinet_downloads/zip/`:
   ```bash
   # Run incremental import
   python claude_2025-10-26_incremental_import.py
   ```
   - Processes only new files
   - Skips already imported ones
   - Takes a few minutes

3. **After 2 hours** - more files arrive:
   ```bash
   # Run again
   python claude_2025-10-26_incremental_import.py
   ```
   - Again, only processes new files
   - Fast and efficient

## What Gets Imported

From each ZIP file:
- Company information → `edinet.companies` table
- Financial data (sales, profits, etc.) → `edinet.financial_data` table
- Import log → `edinet.import_log` table

## Verify Import Results

After import, check what was imported:
```bash
python EDINET/importers/claude_2025-10-26_verify_import.py
```

Or query the database:
```sql
-- Check recent imports
SELECT * FROM edinet.import_log
ORDER BY import_date DESC
LIMIT 10;

-- Check total records
SELECT COUNT(*) FROM edinet.financial_data;

-- Check companies
SELECT COUNT(*) FROM edinet.companies;
```

## Troubleshooting

### No data imported from some files

This is normal. Some ZIP files contain only metadata/audit info without financial data.
The system logs these as "no_data" status.

### Want to re-import a file

1. Open: `edinet_downloads/claude_2025-10-26_processed_securities.json`
2. Remove the file entry
3. Run import again

### Clear all data and restart

```sql
-- Warning: This deletes all data!
TRUNCATE edinet.financial_data CASCADE;
TRUNCATE edinet.companies CASCADE;
TRUNCATE edinet.import_log CASCADE;
```

Then delete the processed files list:
```bash
del edinet_downloads\claude_2025-10-26_processed_securities.json
```

## Database Connection

Current settings (from .env):
```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=edinet
POSTGRES_USER=postgres
POSTGRES_PASSWORD=SecurePassword123!
```

## Quick Reference Commands

```bash
# Manual import (Windows)
claude_2025-10-26_import_new_data.bat

# Manual import (Python)
python claude_2025-10-26_incremental_import.py

# Setup scheduled task
python claude_2025-10-26_setup_scheduled_import.py

# Verify import
python EDINET/importers/claude_2025-10-26_verify_import.py

# View scheduled task
schtasks /Query /TN EDINET_Incremental_Import

# Run scheduled task manually
schtasks /Run /TN EDINET_Incremental_Import

# Delete scheduled task
schtasks /Delete /TN EDINET_Incremental_Import /F
```

## Summary

✓ **Automatic tracking** - No duplicate imports
✓ **Incremental** - Only new files processed
✓ **Fast** - Skips already imported data
✓ **Flexible** - Manual or scheduled execution
✓ **Safe** - Keeps database credentials secure
