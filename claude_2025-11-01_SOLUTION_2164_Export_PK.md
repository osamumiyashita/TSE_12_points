# Solution: Export Company 2164 PL & BS to Google Sheets

## Status: READY TO EXECUTE (Pending Permission)

### ✅ Completed Steps

1. **Database Schema Verified** - edinet_master and financial_reports tables identified
2. **SQL Query Created** - Comprehensive PL and BS query for company 2164
3. **Data Retrieved Successfully** - 933 rows × 11 columns extracted
4. **Export Script Ready** - `claude_2025-11-01_export_2164_wrapper.py`

### ⚠️ Action Required: Grant Permissions

**Issue:** Service account doesn't have write permission to the Google Spreadsheet

**Solution:** Share the spreadsheet with the service account

#### Steps to Grant Permission:

1. Open the credentials file to find the service account email:
   ```
   postgres_sheets_integration/credentials.json
   ```
   Look for the `client_email` field (format: something@something.iam.gserviceaccount.com)

2. Open your Google Spreadsheet:
   https://docs.google.com/spreadsheets/d/1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls/edit

3. Click "Share" button (top right)

4. Add the service account email with "Editor" permission

5. Click "Send" or "Done"

### 🚀 After Permission Grant

Run the export script:
```bash
python claude_2025-11-01_export_2164_wrapper.py
```

### 📊 Data Summary

**Company:** 2164
**Fiscal Years:** All available in database
**Total Records:** 933 rows
**Data Categories:**
- PL (Profit & Loss): Revenue, Cost of Sales, Gross Profit, SG&A, Operating Profit, Ordinary Income, Net Income
- BS (Balance Sheet): Total Assets, Current/Noncurrent Assets, Cash, Receivables, Inventory, Liabilities, Net Assets, Capital Stock, Retained Earnings

**Sheet Name:** `2025-11-01_1006_FinancialReports_933rows`

### 📁 Files Created

1. **SQL Query:** `claude_2025-11-01_sql_2164_pl_bs.sql`
2. **Export Script:** `claude_2025-11-01_export_2164_wrapper.py`
3. **Batch File:** `claude_2025-11-01_export_2164_pl_bs.bat` (Alternative)

### 🔍 Query Structure

The SQL query retrieves:
- Company code (securities_code)
- Company name (Japanese)
- Fiscal year end date
- XBRL element ID and name
- Period type and label
- Financial value
- Unit reference (e.g., JPY)
- Decimals
- Statement category (categorized for easy filtering)

### 💡 Next Steps

1. Grant service account permission to the spreadsheet
2. Run: `python claude_2025-11-01_export_2164_wrapper.py`
3. New sheet will be created automatically in your spreadsheet
4. Data will be formatted with header styling and auto-resized columns
