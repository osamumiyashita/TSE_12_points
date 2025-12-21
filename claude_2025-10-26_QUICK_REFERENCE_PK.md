# EDINET Automated System - Quick Reference

## Status: ✅ ACTIVE & RUNNING

**Scheduled Task Created:** EDINET_Daily_Sync
**Next Run:** Tomorrow at 00:00 (midnight JST)
**Status:** Ready / Enabled

---

## Control Commands (Copy & Paste)

### Check Status
```bash
python claude_2025-10-26_edinet_control.py status
```

### Stop Automatic Sync
```bash
python claude_2025-10-26_edinet_control.py stop
```

### Start Automatic Sync
```bash
python claude_2025-10-26_edinet_control.py start
```

### Run Sync Now (Manual)
```bash
python claude_2025-10-26_edinet_control.py run
```

### View Logs
```bash
python claude_2025-10-26_edinet_control.py logs
```

---

## What Happens Every Midnight

```
1. Check database → Latest data date
2. Is data >1 year old?
   - NO  → Skip (done)
   - YES → Continue to step 3
3. Search EDINET API for new reports
4. Download new securities reports (max 100)
5. Import to PostgreSQL database
6. Log results to: logs/edinet_daily_sync_YYYYMMDD.log
```

---

## Files & Locations

| Item | Path |
|------|------|
| Control CLI | `claude_2025-10-26_edinet_control.py` |
| Main sync script | `claude_2025-10-26_daily_edinet_sync.py` |
| Downloaded ZIPs | `edinet_downloads/zip/` |
| Logs | `logs/edinet_daily_sync_*.log` |
| Full guide | `claude_2025-10-26_AUTOMATED_SYSTEM_GUIDE.md` |

---

## Database

**Connection:**
```
Host: localhost:5432
Database: edinet
User: postgres
```

**Check latest import:**
```sql
SELECT MAX(import_date) FROM edinet.import_log;
```

---

## Common Tasks

### Morning Check (after midnight run)
```bash
# 1. Check if sync ran
python claude_2025-10-26_edinet_control.py status

# 2. View last log
python claude_2025-10-26_edinet_control.py logs

# 3. Check database
psql -h localhost -U postgres -d edinet -c "SELECT MAX(import_date) FROM edinet.import_log;"
```

### Before Vacation
```bash
# Stop automatic sync
python claude_2025-10-26_edinet_control.py stop
```

### After Vacation
```bash
# Resume automatic sync
python claude_2025-10-26_edinet_control.py start

# Or run manual catch-up
python claude_2025-10-26_edinet_control.py run
```

### Urgent Update Needed
```bash
# Don't wait for midnight - run now
python claude_2025-10-26_edinet_control.py run
```

---

## Troubleshooting

### Task didn't run at midnight?

**Check:**
```bash
python claude_2025-10-26_edinet_control.py status
```

**Common causes:**
- Computer was off/sleeping
- Task is disabled (Status shows "Disabled")

**Fix:**
```bash
python claude_2025-10-26_edinet_control.py start
python claude_2025-10-26_edinet_control.py run  # Run manually
```

### No new data imported?

**This is normal if:**
- Latest data < 1 year old
- No new reports on EDINET

**Check log:**
```bash
type logs\edinet_daily_sync_YYYYMMDD.log
```

---

## Support

**Full Documentation:**
See: `claude_2025-10-26_AUTOMATED_SYSTEM_GUIDE.md`

**Incremental Import Guide:**
See: `claude_2025-10-26_IMPORT_GUIDE.md`

---

## System Health Check

Run this every Monday:
```bash
# 1. Status
python claude_2025-10-26_edinet_control.py status

# 2. Latest log
python claude_2025-10-26_edinet_control.py logs

# 3. Database check
psql -h localhost -U postgres -d edinet -c "
SELECT
  COUNT(*) as total_records,
  MAX(import_date) as latest_import,
  COUNT(DISTINCT edinet_code) as total_companies
FROM edinet.import_log;"
```

---

**System is ready and will run automatically every midnight (00:00 JST)** ✅
