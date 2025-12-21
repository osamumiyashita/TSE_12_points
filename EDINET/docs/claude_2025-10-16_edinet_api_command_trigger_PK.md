# EDINET API Command Trigger System

## 🎯 Magic Command: `EDINET_API_company_info_download`

When you say this command, Claude will automatically:
1. Ask for company code and years
2. Fetch data from EDINET API
3. Download financial reports
4. Parse XBRL data
5. Update PostgreSQL database
6. Show you the results

## 📝 Usage Examples

### Example 1: Basic Usage
```
You: "EDINET_API_company_info_download"
Claude: "Please provide company code and years"
You: "1929 and 5years"
Claude: [Automatically processes everything]
```

### Example 2: Direct Command
```
You: "I would like to add data of 1929 and 5years"
Claude: [Understands and executes EDINET_API_company_info_download automatically]
```

### Example 3: Multiple Companies
```
You: "Get EDINET data for companies 1929, 9983, 7203 for 3 years each"
Claude: [Processes each company sequentially]
```

## 🔧 How It Works

### Automatic Process Flow:
```python
# When you trigger the command, this happens automatically:

1. Parse your input:
   - Company code: "1929" → Securities code or EDINET code
   - Years: "5years" → 5 years of historical data

2. Connect to EDINET API:
   - Search for documents in date range
   - Filter for annual reports (有価証券報告書)

3. Download documents:
   - Fetch XBRL ZIP files
   - Extract financial data

4. Update database:
   - Insert/update company info
   - Store document metadata
   - Add financial records

5. Report results:
   - Documents found: X
   - Records inserted: Y
   - Any errors encountered
```

## 🚀 Quick Commands

### Single Company
```python
# Just say:
"EDINET_API_company_info_download for 1929 5years"

# Or:
"Download EDINET data: 1929, 5 years"

# Or:
"Get 日特建設 (1929) last 5 years from EDINET"
```

### Multiple Companies
```python
# Say:
"Download EDINET data for:
- 1929 (Nittoc) - 5 years
- 9983 (Fast Retailing) - 3 years
- 7203 (Toyota) - 10 years"
```

### By EDINET Code
```python
# Say:
"EDINET_API_company_info_download E00142 3years"
```

## 📊 What Gets Downloaded

### Document Types:
- **有価証券報告書** (Annual Securities Report) - Primary focus
- Can extend to:
  - 四半期報告書 (Quarterly Reports)
  - 半期報告書 (Semi-annual Reports)
  - 臨時報告書 (Extraordinary Reports)

### Data Extracted:
- Company information
- Financial statements
- Balance sheet items
- Income statement items
- Cash flow data
- Segment information
- Employee data
- Corporate governance info

## 🔌 Database Updates

### Tables Updated:
1. **companies**
   - edinet_code
   - company_name
   - securities_code

2. **documents**
   - document_id
   - doc_id (from EDINET)
   - fiscal_year_end
   - submission_date
   - file_path

3. **financial_data**
   - All XBRL elements
   - Values and units
   - Context information

## ⚙️ Configuration

### API Settings (Optional):
```python
# If you have an EDINET API key, add to environment:
os.environ['EDINET_API_KEY'] = 'your_api_key_here'
```

### Rate Limits:
- Default: 1 request per second
- Daily limit: Depends on API tier
- Automatic retry on failure

## 🛠️ Manual Execution

### From Command Line:
```bash
# Single company
python claude_2025-10-16_edinet_api_auto_downloader.py 1929 5years

# With EDINET code
python claude_2025-10-16_edinet_api_auto_downloader.py E00142 3years
```

### From Python:
```python
from claude_2025_10_16_edinet_api_auto_downloader import EDINET_API_company_info_download

# Execute download
results = EDINET_API_company_info_download("1929", "5years")
print(results)
```

## 📈 Advanced Usage

### Custom Date Range:
```python
processor = EDINETTransactionProcessor()
results = processor.process_company_data(
    company_code="1929",
    years=5
)
```

### Batch Processing:
```python
companies = ["1929", "9983", "7203"]
for code in companies:
    EDINET_API_company_info_download(code, "5years")
    time.sleep(10)  # Rate limiting
```

## 🔍 Checking Results

### View in Database:
```sql
-- Check latest documents for a company
SELECT * FROM documents
WHERE edinet_code = 'E00142'
ORDER BY submission_date DESC;

-- Get financial data
SELECT * FROM financial_data
WHERE document_id IN (
    SELECT document_id FROM documents
    WHERE edinet_code = 'E00142'
    AND fiscal_year_end >= '2020-01-01'
);
```

### Export to Excel:
```python
client = EDINETDatabaseClient()
df = client.get_company_financials("E00142")
client.export_to_excel(df, "nittoc_edinet_data.xlsx")
```

## ⚠️ Important Notes

1. **Rate Limiting**: EDINET API has rate limits - automatic delays are built in
2. **Data Size**: Annual reports can be large (10-50MB each)
3. **Processing Time**: Expect 2-5 minutes per year of data
4. **Storage**: Ensure sufficient disk space for downloads
5. **Network**: Stable internet connection required

## 🎯 Claude's Automatic Recognition

Claude will automatically recognize these patterns:
- "EDINET_API_company_info_download"
- "Download EDINET data"
- "Get [company] from EDINET"
- "Add [code] data for [X] years"
- "Fetch 有価証券報告書 for [company]"

Just mention any of these, and Claude will:
1. ✅ Understand your intent
2. ✅ Execute the download
3. ✅ Update the database
4. ✅ Report the results

---
*Command Trigger System Ready!*
*Created: October 16, 2025*