# 🚀 Smart EDINET API System - Quick Guide

## ⚡ What This Does (In 10 Seconds)

**You say:** `"Download 1929,3185,7203 for 10 years"`

**System does:**
1. Securities codes → EDINET codes (automatic mapping)
2. Find all annual reports via EDINET API
3. Download XBRL files in parallel
4. Convert and import to PostgreSQL
5. Done! ✅

## 📝 Simple Commands

### Basic Usage
```bash
# Single company, 10 years
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "3185" --years 10

# Multiple companies, 5 years
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "1929,3185,7203,6758" --years 5

# Interactive mode (just run and it asks you)
python claude_2025-10-20_edinet_api_smart_downloader.py
```

## 🎯 Key Features (Why It's SMART)

### 1. **Automatic Code Mapping**
```
Securities Code (3185) → EDINET Code (E27615) → Company Name (夢展望)
```
- No need to know EDINET codes
- Caches mappings for speed
- Updates database automatically

### 2. **Efficient API Usage**
- Parallel downloads
- Smart date searching (knows when reports are typically filed)
- Rate limiting to respect API
- Caches to avoid redundant calls

### 3. **Direct Database Import**
- No manual CSV conversion needed
- Extracts company info automatically
- Handles duplicates intelligently

## 🏗️ EDINET System Structure (Quick Understanding)

### EDINET API v2 Endpoints
```
1. Document List API
   https://disclosure2.edinet-fsa.go.jp/api/v2/documents.json
   - Search by date, type, EDINET code
   - Returns document IDs

2. Document Download API
   https://disclosure2.edinet-fsa.go.jp/api/v2/documents/{docID}
   - Type 1: XBRL (structured data)
   - Type 2: PDF (human readable)
   - Type 3: Attachments
   - Type 4: English docs
```

### Document Types (Important!)
```
120 = Annual Securities Report (有価証券報告書) ← What we want
140 = Quarterly Report (四半期報告書)
170 = Semi-Annual Report (半期報告書)
```

### Typical Timeline (Japanese Companies)
```
March 31: Fiscal year end (most companies)
June 20-30: Annual reports filed (3 months later)
```

## 💡 Smart Search Strategy

The system uses this intelligent search pattern:

```python
For each year requested:
  1. Check June first (most common)
  2. Then July, May, August (next most common)
  3. Then other months if needed

  Stop when found → Move to next year
```

This dramatically reduces API calls!

## 🔄 Full Process Flow

```
USER INPUT: "1929,3185,7203" + "10 years"
     ↓
[1] MAP CODES
    1929 → E00142 (日特建設)
    3185 → E27615 (夢展望)
    7203 → E01777 (トヨタ)
     ↓
[2] SEARCH REPORTS (Per Company)
    E00142: Find 10 annual reports (2015-2024)
    E27615: Find 10 annual reports (2015-2024)
    E01777: Find 10 annual reports (2015-2024)
     ↓
[3] DOWNLOAD XBRL (Parallel)
    30 files downloading simultaneously
     ↓
[4] PARSE & IMPORT
    Extract: Company info, financials, all data
    Import: ~1,500 records per report
     ↓
[5] COMPLETE
    30 reports × 1,500 records = 45,000 data points
    Time: ~5 minutes (not hours!)
```

## 📊 Database Structure (Automatic)

```sql
companies
├── edinet_code (E27615)
├── company_name (夢展望株式会社)
├── securities_code (3185)
└── updated_at

financial_reports
├── edinet_code (FK)
├── fiscal_year_end (2024-03-31)
├── element_id (Revenue, Assets, etc.)
├── value (4499651000)
└── ~1,500 rows per report
```

## 🚀 Performance Tips

### Fast Mode (Recommended)
```bash
# Use cached mappings, parallel downloads
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "1929,3185" --years 5
```

### Batch Mode (Multiple Companies)
```bash
# Process up to 10 companies at once
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "1929,3185,7203,6758,9983,4755,7974,6861,9432,3382" --years 3
```

## ⚠️ API Limitations & Solutions

### EDINET API Limits
- **Rate limit**: ~1 request/second
- **Solution**: Built-in delays and caching

### Document Availability
- **Issue**: Reports available ~3 months after fiscal year end
- **Solution**: Smart date searching

### XBRL Parsing
- **Challenge**: Complex XML structure
- **Solution**: Using established parsers + custom logic

## 🔧 Troubleshooting

### "Can't find EDINET code"
- Company might be delisted
- Try searching manually first
- Add to cache: `UPDATE companies SET securities_code = 'XXXX' WHERE edinet_code = 'EXXXXX'`

### "No reports found"
- Company might be newly listed
- Check available years
- Try shorter time period

### "Import failed"
- Check PostgreSQL is running
- Verify XBRL format hasn't changed
- Check disk space

## 📈 Usage Examples

### Example 1: Tech Giants (5 years)
```bash
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "6758,7974,4755,9984" --years 5
# Sony, Nintendo, Rakuten, Softbank
```

### Example 2: Auto Industry (10 years)
```bash
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "7203,7201,7261,7267" --years 10
# Toyota, Nissan, Mazda, Honda
```

### Example 3: Your Portfolio
```bash
python claude_2025-10-20_edinet_api_smart_downloader.py --codes "YOUR_CODES_HERE" --years 10
```

## 🎯 Key Advantages

1. **No Manual Downloads** - API does everything
2. **No EDINET Code Knowledge** - Uses securities codes
3. **Parallel Processing** - Multiple companies at once
4. **Smart Caching** - Remembers previous lookups
5. **Automatic Import** - Straight to database

## 📝 Quick Reference

| What You Want | Command |
|--------------|---------|
| 1 company, 10 years | `--codes "3185" --years 10` |
| 5 companies, 5 years | `--codes "1929,3185,7203,6758,9983" --years 5` |
| Interactive mode | Just run without arguments |
| Check what's imported | Query PostgreSQL database |

## 🚦 Status Messages

- `✓` Success
- `⚠` Warning (non-critical)
- `✗` Error (needs attention)
- `📥` Downloading
- `📊` Processing
- `🔍` Searching

---

**Bottom Line:** Just give securities codes and years. System handles EVERYTHING else smartly! 🎯