# How to Share Google Spreadsheet with Service Account

## Quick Solution: CSV Export ✅ COMPLETED

**File created:** `claude_2025-11-01_company_2164_PL_BS_2025-11-01_121426.csv`

**Data:** 933 rows of PL & BS data for company 2164

### To Upload to Google Sheets:

1. **Open your spreadsheet:**
   https://docs.google.com/spreadsheets/d/1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls/edit

2. **Import the CSV:**
   - Click: **File** → **Import**
   - Click: **Upload** tab
   - Click: **Select a file from your device**
   - Choose: `claude_2025-11-01_company_2164_PL_BS_2025-11-01_121426.csv`
   - Import location: **Insert new sheet(s)**
   - Click: **Import data**

---

## For Future Automated Exports: Share with Service Account

To enable direct automated exports without manual CSV upload:

### Step 1: Find Service Account Email

The service account email is:
```
heets-api-service@j-phoenix-sheets.iam.gserviceaccount.com
```

### Step 2: Share Spreadsheet

1. Open your Google Spreadsheet:
   https://docs.google.com/spreadsheets/d/1PEAlwLST3pRGgR8eiDNPg0DzIOUeLRcHulQS0mH3fls/edit

2. Click **Share** button (top-right corner)

3. In the "Add people and groups" field, enter:
   ```
   heets-api-service@j-phoenix-sheets.iam.gserviceaccount.com
   ```

4. Set permission to **Editor**

5. **IMPORTANT:** Uncheck "Notify people" (service accounts don't receive emails)

6. Click **Share** or **Done**

### Step 3: Run Automated Export

After sharing, you can run:
```bash
python claude_2025-11-01_export_2164_wrapper.py
```

This will automatically:
- Query the database
- Create a new sheet in your spreadsheet
- Upload the data with formatted headers
- Auto-resize columns

---

## Data Structure

### Columns in the Export:

1. **securities_code** - Stock code (2164)
2. **company_name_jp** - Company name in Japanese
3. **fiscal_year_end** - Fiscal year end date
4. **element_id** - XBRL element identifier
5. **element_name_jp** - Element name in Japanese
6. **period_type** - Period type (instant/duration)
7. **period_label_jp** - Period label in Japanese
8. **value** - Financial value
9. **unit_ref** - Unit (JPY, shares, etc.)
10. **decimals** - Decimal precision
11. **statement_category** - Categorized statement type

### Categories:

**Profit & Loss (PL):**
- 1_PL_Revenue
- 2_PL_CostOfSales
- 3_PL_GrossProfit
- 4_PL_SGA
- 5_PL_OperatingProfit
- 6_PL_OrdinaryIncome
- 7_PL_NetIncome

**Balance Sheet - Assets (A):**
- A1_BS_TotalAssets
- A2_BS_CurrentAssets
- A3_BS_NoncurrentAssets
- A4_BS_Cash
- A5_BS_Receivables
- A6_BS_Inventory

**Balance Sheet - Liabilities (L):**
- L1_BS_TotalLiabilities
- L2_BS_CurrentLiabilities
- L3_BS_NoncurrentLiabilities

**Balance Sheet - Equity (E):**
- E1_BS_NetAssets
- E2_BS_CapitalStock
- E3_BS_RetainedEarnings

---

## Files Created

1. `claude_2025-11-01_company_2164_PL_BS_2025-11-01_121426.csv` - **READY TO IMPORT**
2. `claude_2025-11-01_sql_2164_pl_bs.sql` - SQL query
3. `claude_2025-11-01_export_2164_wrapper.py` - Automated export script
4. `claude_2025-11-01_export_2164_to_csv.py` - CSV export script
