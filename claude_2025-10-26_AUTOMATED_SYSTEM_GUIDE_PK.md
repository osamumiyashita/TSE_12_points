# EDINET Automated Sync System

## Overview

This is a **fully automated system** that runs daily at midnight (00:00 JST) to:
1. ✓ Check your PostgreSQL database for latest data
2. ✓ If data is >1 year old, check EDINET API for new reports
3. ✓ Download new securities reports automatically
4. ✓ Import them into the database
5. ✓ Log everything for monitoring

**Control via CLI**: You can start/stop/check status anytime through Claude CLI

---

## Quick Start

### Step 1: Initial Setup (One Time)

```bash
python claude_2025-10-26_edinet_control.py setup
```

This creates a Windows scheduled task that runs daily at midnight (00:00 JST).

### Step 2: Verify It's Running

```bash
python claude_2025-10-26_edinet_control.py status
```

You should see:
- Status: Ready
- Next Run Time: Today 00:00 or Tomorrow 00:00

**That's it!** The system is now running automatically.

---

## Control Commands (Claude CLI)

### Check Status
```bash
python claude_2025-10-26_edinet_control.py status
```
Shows: Current status, last run time, next scheduled run

### Stop Automatic Sync
```bash
python claude_2025-10-26_edinet_control.py stop
```
Disables the scheduled task (won't run at midnight)

### Start Automatic Sync
```bash
python claude_2025-10-26_edinet_control.py start
```
Enables the scheduled task again

### Run Manually Now
```bash
python claude_2025-10-26_edinet_control.py run
```
Runs the sync immediately (doesn't wait for midnight)

### View Recent Logs
```bash
python claude_2025-10-26_edinet_control.py logs
```
Lists recent log files

### Remove System
```bash
python claude_2025-10-26_edinet_control.py remove
```
Completely removes the scheduled task

---

## How It Works

### Daily Flow (Automatic at Midnight)

```
00:00 JST - System wakes up
    ↓
Check database for latest data
    ↓
Is data >1 year old? ──NO──→ Done (skip sync)
    ↓ YES
Search EDINET API for new reports (from last date to today)
    ↓
Found new reports?
    ↓ YES
Download new ZIP files (max 100 per run)
    ↓
Import to PostgreSQL database
    ↓
Log results → logs/edinet_daily_sync_YYYYMMDD.log
    ↓
Done
```

### Smart Detection

The system **automatically** determines if sync is needed:
- If latest data is < 1 year old → **Skip** (saves time/bandwidth)
- If latest data is > 1 year old → **Sync** (download & import)
- If no data exists → **Full sync** (download last 7 days)

---

## Files Created

| File | Purpose |
|------|---------|
| `claude_2025-10-26_edinet_control.py` | **CLI control script** (main interface) |
| `claude_2025-10-26_daily_edinet_sync.py` | Main sync orchestration script |
| `claude_2025-10-26_run_daily_sync.bat` | Auto-generated wrapper (for scheduled task) |
| `logs/edinet_daily_sync_YYYYMMDD.log` | Daily log files |

---

## Configuration

### Environment Variables (from `.env`)

```bash
# EDINET API
EDINET_API_KEY=96d915fc8cfa43d496e0b31f6398adf0

# PostgreSQL Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=edinet
POSTGRES_USER=postgres
POSTGRES_PASSWORD=SecurePassword123!

# Download Location
# ZIP files saved to: edinet_downloads/zip/
```

### Thresholds (customizable in script)

```python
DATA_AGE_THRESHOLD_DAYS = 365  # Sync if data >1 year old
MAX_DOWNLOADS_PER_RUN = 100    # Limit downloads per run
```

---

## Monitoring

### Check Last Run

```bash
python claude_2025-10-26_edinet_control.py status
```

Look for "Last Run Time"

### View Log Files

```bash
python claude_2025-10-26_edinet_control.py logs
```

Then open the latest log file:
```bash
type logs\edinet_daily_sync_20251026.log
```

### Check Database

```sql
-- Last import time
SELECT MAX(import_date) FROM edinet.import_log;

-- Recent imports
SELECT * FROM edinet.import_log
ORDER BY import_date DESC
LIMIT 10;

-- Total records
SELECT COUNT(*) FROM edinet.financial_data;
```

---

## Typical Usage Scenarios

### Scenario 1: Normal Operation
```bash
# One-time setup
python claude_2025-10-26_edinet_control.py setup

# Check it's running
python claude_2025-10-26_edinet_control.py status

# Let it run automatically every midnight
# (No action needed - fully automatic!)
```

### Scenario 2: Temporarily Stop Sync
```bash
# Stop before weekend/vacation
python claude_2025-10-26_edinet_control.py stop

# Resume when back
python claude_2025-10-26_edinet_control.py start
```

### Scenario 3: Manual Run
```bash
# Need data NOW (don't wait for midnight)
python claude_2025-10-26_edinet_control.py run
```

### Scenario 4: Troubleshooting
```bash
# Check status
python claude_2025-10-26_edinet_control.py status

# View logs
python claude_2025-10-26_edinet_control.py logs

# Run manually to see real-time output
python claude_2025-10-26_edinet_control.py run
```

---

## Troubleshooting

### Task not running at midnight

**Check status:**
```bash
python claude_2025-10-26_edinet_control.py status
```

**Common causes:**
- Computer was off/sleeping at midnight
- Task is disabled (Status: Disabled)
- Permission issues

**Solution:**
```bash
# Ensure task is enabled
python claude_2025-10-26_edinet_control.py start

# Or run manually
python claude_2025-10-26_edinet_control.py run
```

### No new data being imported

**This is normal if:**
- Latest data in DB is < 1 year old
- No new reports on EDINET

**Check log file:**
```bash
type logs\edinet_daily_sync_YYYYMMDD.log
```

Look for:
```
Data age: X days
✓ Data is recent (<365 days) - no sync needed
```

### Database connection failed

**Check:**
1. PostgreSQL is running
2. Credentials in `.env` are correct
3. Database `edinet` exists

**Test connection:**
```bash
psql -h localhost -U postgres -d edinet
```

### EDINET API errors

**Common issues:**
- Invalid API key → Check `EDINET_API_KEY` in `.env`
- Rate limiting → System respects 1 req/sec limit
- Network issues → Check internet connection

---

## Advanced Configuration

### Change Schedule Time

Edit the scheduled task in Task Scheduler:
1. Press `Win+R`, type `taskschd.msc`
2. Find: `EDINET_Daily_Sync`
3. Right-click → Properties → Triggers
4. Change time from `00:00` to desired time

Or recreate task:
```bash
python claude_2025-10-26_edinet_control.py remove
python claude_2025-10-26_edinet_control.py setup
```

### Adjust Age Threshold

Edit `claude_2025-10-26_daily_edinet_sync.py`:
```python
DATA_AGE_THRESHOLD_DAYS = 30  # Sync if data >30 days old (instead of 365)
```

### Limit Downloads

Edit `claude_2025-10-26_daily_edinet_sync.py`:
```python
MAX_DOWNLOADS_PER_RUN = 50  # Download max 50 files per run (instead of 100)
```

---

## System Architecture

```
┌─────────────────────────────────────────────┐
│   Windows Task Scheduler (Midnight JST)    │
└──────────────────┬──────────────────────────┘
                   │ Triggers
                   ↓
┌─────────────────────────────────────────────┐
│  claude_2025-10-26_run_daily_sync.bat      │
│  (Wrapper)                                  │
└──────────────────┬──────────────────────────┘
                   │ Calls
                   ↓
┌─────────────────────────────────────────────┐
│  claude_2025-10-26_daily_edinet_sync.py    │
│  (Main Orchestration)                       │
│                                              │
│  1. Check DB latest date                    │
│  2. Determine if sync needed (>1 year?)     │
│  3. Search EDINET API for new reports       │
│  4. Download new ZIP files                  │
│  5. Import to database                      │
│  6. Log results                             │
└──────────────────┬──────────────────────────┘
                   │ Uses
                   ↓
┌─────────────────────────────────────────────┐
│  Supporting Scripts:                        │
│  - claude_2025-10-26_incremental_import.py │
│  - EDINET API                               │
│  - PostgreSQL Database                      │
└─────────────────────────────────────────────┘
```

---

## Logs Location

Daily logs are stored in:
```
logs/edinet_daily_sync_YYYYMMDD.log
```

Example log content:
```
2025-10-26 00:00:01 - INFO - EDINET Daily Sync Started
2025-10-26 00:00:02 - INFO - ✓ Connected to database
2025-10-26 00:00:02 - INFO - Latest data in database: 2024-10-20
2025-10-26 00:00:02 - INFO - Data age: 371 days
2025-10-26 00:00:02 - INFO - ✓ Data is outdated (>365 days) - sync needed
2025-10-26 00:00:02 - INFO - Searching EDINET for reports from 2024-10-20...
2025-10-26 00:01:45 - INFO - ✓ Found 150 new securities reports
2025-10-26 00:01:45 - INFO - Downloading 100 reports...
2025-10-26 00:05:23 - INFO - ✓ Downloaded 100 new files
2025-10-26 00:05:23 - INFO - Running incremental import...
2025-10-26 00:15:42 - INFO - ✓ Import completed successfully
2025-10-26 00:15:42 - INFO - EDINET Daily Sync Completed
```

---

## Security Notes

- ✓ API key stored in `.env` (not committed to git)
- ✓ Database password in `.env` (not committed to git)
- ✓ Scheduled task runs under your user account
- ✓ All data stays on your local machine

---

## Summary

**After setup, the system is 100% automatic:**
- ✓ Runs every midnight (00:00 JST)
- ✓ Checks if sync is needed
- ✓ Downloads new reports from EDINET
- ✓ Imports to PostgreSQL
- ✓ Logs everything
- ✓ Control via CLI anytime

**You only need to:**
1. Run `setup` once
2. Optionally check `status` or `logs`
3. Use `stop`/`start` to control it

**The computer must be:**
- Powered on at midnight
- Connected to the internet
- PostgreSQL service running
