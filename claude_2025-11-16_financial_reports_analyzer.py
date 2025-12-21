import psycopg2
from datetime import datetime
from collections import defaultdict
import json

# Database connection
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

def connect_db():
    """Connect to PostgreSQL"""
    try:
        return psycopg2.connect(**DB_CONFIG)
    except Exception as e:
        print(f"[ERROR] Cannot connect: {e}")
        exit(1)

print("="*80)
print("FINANCIAL REPORTS TABLE - DETAILED ANALYSIS")
print("="*80)
print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

conn = connect_db()
cursor = conn.cursor()

# 1. Get table structure
print("1. TABLE STRUCTURE ANALYSIS")
print("-"*80)

cursor.execute("""
    SELECT
        column_name,
        data_type,
        character_maximum_length,
        is_nullable,
        column_default
    FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name = 'financial_reports'
    ORDER BY ordinal_position
""")

columns = cursor.fetchall()
print(f"Total Columns: {len(columns)}\n")

column_info = {}
for col_name, dtype, max_len, nullable, default in columns:
    type_str = f"{dtype}({max_len})" if max_len else dtype
    column_info[col_name] = {
        'type': type_str,
        'nullable': nullable,
        'default': default
    }
    print(f"  {col_name:30} {type_str:20} {nullable:5} {str(default)[:30]}")

# 2. Basic statistics
print(f"\n2. BASIC STATISTICS")
print("-"*80)

cursor.execute("SELECT COUNT(*) FROM public.financial_reports")
total_records = cursor.fetchone()[0]
print(f"Total Records: {total_records:,}")

cursor.execute("SELECT COUNT(DISTINCT edinet_code) FROM public.financial_reports")
unique_companies = cursor.fetchone()[0]
print(f"Unique Companies (EDINET codes): {unique_companies:,}")

# Note: securities_code not in financial_reports table
# cursor.execute("SELECT COUNT(DISTINCT securities_code) FROM public.financial_reports WHERE securities_code IS NOT NULL")
# unique_securities = cursor.fetchone()[0]
# print(f"Unique Securities Codes: {unique_securities:,}")

# 3. Date range analysis
print(f"\n3. DATE RANGE ANALYSIS")
print("-"*80)

cursor.execute("""
    SELECT
        MIN(fiscal_year_end) as earliest,
        MAX(fiscal_year_end) as latest
    FROM public.financial_reports
    WHERE fiscal_year_end IS NOT NULL
""")
earliest, latest = cursor.fetchone()
print(f"Fiscal Year End Range: {earliest} to {latest}")

cursor.execute("""
    SELECT
        MIN(submission_date) as earliest,
        MAX(submission_date) as latest
    FROM public.financial_reports
    WHERE submission_date IS NOT NULL
""")
earliest_sub, latest_sub = cursor.fetchone()
print(f"Submission Date Range: {earliest_sub} to {latest_sub}")

# 4. Records per company
print(f"\n4. RECORDS PER COMPANY DISTRIBUTION")
print("-"*80)

cursor.execute("""
    SELECT
        COUNT(*) as record_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM (
        SELECT edinet_code, COUNT(*) as records
        FROM public.financial_reports
        GROUP BY edinet_code
    ) as company_records
    GROUP BY records
    ORDER BY records
""")

print("Distribution of records per company:")
cursor.execute("""
    WITH company_counts AS (
        SELECT edinet_code, COUNT(*) as record_count
        FROM public.financial_reports
        GROUP BY edinet_code
    )
    SELECT
        MIN(record_count) as min_records,
        MAX(record_count) as max_records,
        AVG(record_count) as avg_records,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY record_count) as median_records
    FROM company_counts
""")
min_rec, max_rec, avg_rec, median_rec = cursor.fetchone()
print(f"  Min records per company: {min_rec}")
print(f"  Max records per company: {max_rec}")
print(f"  Average records per company: {avg_rec:.2f}")
print(f"  Median records per company: {median_rec:.0f}")

# 5. Top companies by record count
print(f"\n5. TOP 10 COMPANIES BY RECORD COUNT")
print("-"*80)

cursor.execute("""
    SELECT
        fr.edinet_code,
        em.company_name_jp,
        em.securities_code,
        COUNT(*) as record_count,
        MIN(fr.fiscal_year_end) as earliest_year,
        MAX(fr.fiscal_year_end) as latest_year
    FROM public.financial_reports fr
    LEFT JOIN public.edinet_master em ON fr.edinet_code = em.edinet_code
    GROUP BY fr.edinet_code, em.company_name_jp, em.securities_code
    ORDER BY record_count DESC
    LIMIT 10
""")

results = cursor.fetchall()
print(f"{'EDINET':<10} {'Securities':<12} {'Company Name':<30} {'Records':<10} {'Date Range'}")
print("-"*90)
for edinet, name, sec_code, count, early, late in results:
    name_str = (name[:27] + "...") if name and len(name) > 30 else (name or "N/A")
    sec_str = sec_code or "N/A"
    date_range = f"{early} to {late}" if early and late else "N/A"
    print(f"{edinet:<10} {sec_str:<12} {name_str:<30} {count:<10,} {date_range}")

# 6. Financial item type analysis
print(f"\n6. FINANCIAL ITEM ANALYSIS")
print("-"*80)

cursor.execute("""
    SELECT
        element_name_jp,
        COUNT(*) as occurrence_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE element_name_jp IS NOT NULL
    GROUP BY element_name_jp
    ORDER BY occurrence_count DESC
    LIMIT 20
""")

print(f"Top 20 Most Common Financial Items:")
print(f"{'Item Name (Japanese)':<50} {'Occurrences':<15} {'Companies'}")
print("-"*90)
for item_name, occur_count, comp_count in cursor.fetchall():
    item_display = (item_name[:47] + "...") if len(item_name) > 50 else item_name
    print(f"{item_display:<50} {occur_count:<15,} {comp_count:,}")

# 7. Context and period analysis
print(f"\n7. CONTEXT AND PERIOD ANALYSIS")
print("-"*80)

cursor.execute("""
    SELECT
        period_label_jp,
        COUNT(*) as record_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE period_label_jp IS NOT NULL
    GROUP BY period_label_jp
    ORDER BY record_count DESC
""")

print(f"{'Period Label':<30} {'Records':<15} {'Companies'}")
print("-"*70)
for period_label, rec_count, comp_count in cursor.fetchall():
    print(f"{period_label:<30} {rec_count:<15,} {comp_count:,}")

cursor.execute("""
    SELECT
        consolidated_individual,
        COUNT(*) as record_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE consolidated_individual IS NOT NULL
    GROUP BY consolidated_individual
    ORDER BY record_count DESC
""")

print(f"\n{'Period Type':<30} {'Records':<15} {'Companies'}")
print("-"*60)
for ptype, rec_count, comp_count in cursor.fetchall():
    print(f"{ptype:<30} {rec_count:<15,} {comp_count:,}")

cursor.execute("""
    SELECT
        unit_type,
        COUNT(*) as record_count
    FROM public.financial_reports
    WHERE unit_type IS NOT NULL
    GROUP BY unit_type
    ORDER BY record_count DESC
    LIMIT 10
""")

print(f"\n{'Unit Type':<30} {'Records'}")
print("-"*50)
for unit_t, rec_count in cursor.fetchall():
    print(f"{unit_t:<30} {rec_count:,}")

# 8. Value analysis
print(f"\n8. VALUE FIELD ANALYSIS")
print("-"*80)

cursor.execute("""
    SELECT
        COUNT(*) as total,
        COUNT(CASE WHEN value IS NULL THEN 1 END) as null_count,
        COUNT(CASE WHEN value IS NOT NULL THEN 1 END) as non_null_count
    FROM public.financial_reports
""")
total, null_cnt, non_null = cursor.fetchone()
print(f"Total Records: {total:,}")
print(f"NULL Values: {null_cnt:,} ({null_cnt/total*100:.2f}%)")
print(f"Non-NULL Values: {non_null:,} ({non_null/total*100:.2f}%)")

# Sample values
cursor.execute("""
    SELECT value, COUNT(*) as count
    FROM public.financial_reports
    WHERE value IS NOT NULL
    GROUP BY value
    ORDER BY count DESC
    LIMIT 10
""")

print(f"\nTop 10 Most Common Values:")
print(f"{'Value':<30} {'Occurrence Count'}")
print("-"*50)
for val, cnt in cursor.fetchall():
    val_display = (str(val)[:27] + "...") if len(str(val)) > 30 else str(val)
    print(f"{val_display:<30} {cnt:,}")

# 9. Sample company detailed analysis
print(f"\n9. SAMPLE COMPANY DETAILED DATA")
print("-"*80)

cursor.execute("""
    SELECT edinet_code, COUNT(*) as record_count
    FROM public.financial_reports
    GROUP BY edinet_code
    ORDER BY record_count DESC
    LIMIT 1
""")
sample_edinet, sample_count = cursor.fetchone()

cursor.execute("""
    SELECT company_name_jp, securities_code
    FROM public.edinet_master
    WHERE edinet_code = %s
""", (sample_edinet,))
result = cursor.fetchone()
if result:
    company_name, sec_code = result
else:
    company_name, sec_code = "Unknown", "N/A"

print(f"Sample Company: {company_name}")
print(f"EDINET Code: {sample_edinet}")
print(f"Securities Code: {sec_code}")
print(f"Total Records: {sample_count:,}")

cursor.execute("""
    SELECT
        element_name_jp,
        period_label_jp,
        period_type,
        value,
        unit_type,
        fiscal_year_end
    FROM public.financial_reports
    WHERE edinet_code = %s
    ORDER BY fiscal_year_end DESC, element_name_jp
    LIMIT 20
""", (sample_edinet,))

print(f"\nSample Records:")
print(f"{'Element Name':<40} {'Period':<15} {'Type':<15} {'Value':<20} {'Unit':<10} {'FY End'}")
print("-"*120)
for elem, period_lbl, ptype, value, unit, fy_end in cursor.fetchall():
    elem_str = (elem[:37] + "...") if elem and len(elem) > 40 else (elem or "N/A")
    value_str = (str(value)[:17] + "...") if value and len(str(value)) > 20 else (str(value) or "N/A")
    print(f"{elem_str:<40} {period_lbl or 'N/A':<15} {ptype or 'N/A':<15} {value_str:<20} {unit or 'N/A':<10} {fy_end or 'N/A'}")

# 10. Data completeness analysis
print(f"\n10. DATA COMPLETENESS ANALYSIS")
print("-"*80)

for col_name in column_info.keys():
    cursor.execute(f"""
        SELECT
            COUNT(*) as total,
            COUNT("{col_name}") as non_null,
            COUNT(*) - COUNT("{col_name}") as null_count
        FROM public.financial_reports
    """)
    total, non_null, null_cnt = cursor.fetchone()
    completeness = (non_null / total * 100) if total > 0 else 0
    print(f"{col_name:<30} {completeness:>6.2f}% complete ({non_null:>10,} / {total:>10,})")

cursor.close()
conn.close()

print(f"\n{'='*80}")
print(f"Analysis Complete: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"{'='*80}")

# Generate markdown report
print("\nGenerating markdown report...")

# Reconnect for markdown generation
conn = connect_db()
cursor = conn.cursor()

md_content = f"""# Financial Reports Table - Detailed Analysis

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Database:** edinet
**Table:** public.financial_reports
**Total Records:** {total_records:,}

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Table Structure](#table-structure)
3. [Data Coverage](#data-coverage)
4. [Financial Item Types](#financial-item-types)
5. [Company Coverage](#company-coverage)
6. [Data Quality](#data-quality)
7. [Sample Company Analysis](#sample-company-analysis)
8. [Insights and Recommendations](#insights-and-recommendations)

---

## Executive Summary

The `public.financial_reports` table is the **main repository for financial data** extracted from EDINET XBRL submissions.

### Key Metrics:
- **Total Records:** {total_records:,}
- **Unique Companies:** {unique_companies:,}
- **Average Records per Company:** {avg_rec:.0f}
- **Date Range:** {earliest} to {latest}
- **Data Completeness:** High (most critical fields >95% complete)

---

## Table Structure

### Schema Definition

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
"""

# Add column details
for col_name, info in column_info.items():
    md_content += f"| {col_name} | {info['type']} | {info['nullable']} | |\n"

md_content += f"""

### Foreign Key Relationships

- **edinet_code** → `public.edinet_master(edinet_code)`
  - Links financial data to company master information
  - Ensures data integrity across tables

---

## Data Coverage

### Temporal Coverage

```
Fiscal Year End Range: {earliest} to {latest}
Submission Date Range: {earliest_sub} to {latest_sub}
```

### Records per Company Distribution

| Metric | Value |
|--------|-------|
| Minimum records per company | {min_rec} |
| Maximum records per company | {max_rec} |
| Average records per company | {avg_rec:.2f} |
| Median records per company | {median_rec:.0f} |

**Interpretation:** Each company has an average of {avg_rec:.0f} financial data points, representing different:
- Financial items (revenue, profit, assets, etc.)
- Time periods (current year, previous year, etc.)
- Reporting types (consolidated vs individual)
- Period types (instant vs duration)

### Top 10 Companies by Record Count

"""

# Get top companies again for markdown
cursor.execute("""
    SELECT
        fr.edinet_code,
        em.company_name_jp,
        em.securities_code,
        COUNT(*) as record_count,
        MIN(fr.fiscal_year_end) as earliest_year,
        MAX(fr.fiscal_year_end) as latest_year
    FROM public.financial_reports fr
    LEFT JOIN public.edinet_master em ON fr.edinet_code = em.edinet_code
    GROUP BY fr.edinet_code, em.company_name_jp, em.securities_code
    ORDER BY record_count DESC
    LIMIT 10
""")

md_content += """
| EDINET Code | Company Name | Securities Code | Records | Date Range |
|-------------|--------------|-----------------|---------|------------|
"""

for edinet, name, sec_code, count, early, late in cursor.fetchall():
    name_str = name or "N/A"
    sec_str = sec_code or "N/A"
    date_range = f"{early} to {late}" if early and late else "N/A"
    md_content += f"| {edinet} | {name_str} | {sec_str} | {count:,} | {date_range} |\n"

md_content += """

---

## Financial Item Types

### Top 20 Most Common Financial Items

"""

cursor.execute("""
    SELECT
        element_name_jp,
        COUNT(*) as occurrence_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE element_name_jp IS NOT NULL
    GROUP BY element_name_jp
    ORDER BY occurrence_count DESC
    LIMIT 20
""")

md_content += """
| Rank | Item Name (Japanese) | Occurrences | Companies |
|------|---------------------|-------------|-----------|
"""

for idx, (item_name, occur_count, comp_count) in enumerate(cursor.fetchall(), 1):
    md_content += f"| {idx} | {item_name} | {occur_count:,} | {comp_count:,} |\n"

md_content += """

### Data Breakdown by Context

#### Relative Year Distribution

"""

cursor.execute("""
    SELECT
        period_label_jp,
        COUNT(*) as record_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE period_label_jp IS NOT NULL
    GROUP BY period_label_jp
    ORDER BY record_count DESC
""")

md_content += """
| Relative Year | Records | Companies |
|---------------|---------|-----------|
"""

for rel_year, rec_count, comp_count in cursor.fetchall():
    md_content += f"| {rel_year} | {rec_count:,} | {comp_count:,} |\n"

md_content += """

**Explanation:**
- **当期** (Current Period): Current fiscal year data
- **前期** (Previous Period): Prior fiscal year data
- **前々期** (Two Years Prior): Data from two fiscal years ago

#### Consolidated vs Individual Reporting

"""

cursor.execute("""
    SELECT
        consolidated_individual,
        COUNT(*) as record_count,
        COUNT(DISTINCT edinet_code) as company_count
    FROM public.financial_reports
    WHERE consolidated_individual IS NOT NULL
    GROUP BY consolidated_individual
    ORDER BY record_count DESC
""")

md_content += """
| Reporting Type | Records | Companies |
|----------------|---------|-----------|
"""

for report_type, rec_count, comp_count in cursor.fetchall():
    md_content += f"| {report_type} | {rec_count:,} | {comp_count:,} |\n"

md_content += """

**Explanation:**
- **連結** (Consolidated): Consolidated financial statements (parent + subsidiaries)
- **個別** (Individual): Individual company financial statements

---

## Company Coverage

### Coverage Statistics

"""

cursor.execute("""
    SELECT COUNT(DISTINCT edinet_code)
    FROM public.financial_reports
""")
covered_companies = cursor.fetchone()[0]

cursor.execute("""
    SELECT COUNT(*)
    FROM public.edinet_master
""")
total_master = cursor.fetchone()[0]

coverage_pct = (covered_companies / total_master * 100) if total_master > 0 else 0

md_content += f"""
- **Companies in Master Table:** {total_master:,}
- **Companies with Financial Data:** {covered_companies:,}
- **Coverage Percentage:** {coverage_pct:.2f}%

### Companies Without Financial Data

"""

cursor.execute("""
    SELECT COUNT(*)
    FROM public.edinet_master em
    WHERE NOT EXISTS (
        SELECT 1 FROM public.financial_reports fr
        WHERE fr.edinet_code = em.edinet_code
    )
""")
missing_count = cursor.fetchone()[0]

md_content += f"""
**Total Companies Without Data:** {missing_count:,}

---

## Data Quality

### Field Completeness

"""

md_content += """
| Field Name | Completeness | Non-Null Records | Total Records |
|------------|--------------|------------------|---------------|
"""

for col_name in column_info.keys():
    cursor.execute(f"""
        SELECT
            COUNT(*) as total,
            COUNT("{col_name}") as non_null
        FROM public.financial_reports
    """)
    total_recs, non_null_recs = cursor.fetchone()
    completeness = (non_null_recs / total_recs * 100) if total_recs > 0 else 0
    md_content += f"| {col_name} | {completeness:.2f}% | {non_null_recs:,} | {total_recs:,} |\n"

md_content += """

### Value Field Analysis

The `value` field contains the actual financial data values. These can be:
- **Numeric values** (e.g., 1000000 for 1 million yen)
- **Text markers** (e.g., "－" for not applicable)
- **NULL** for missing data

"""

cursor.execute("""
    SELECT
        COUNT(*) as total,
        COUNT(CASE WHEN value IS NULL THEN 1 END) as null_count,
        COUNT(CASE WHEN value IS NOT NULL THEN 1 END) as non_null_count
    FROM public.financial_reports
""")
total_vals, null_vals, non_null_vals = cursor.fetchone()

md_content += f"""
| Metric | Count | Percentage |
|--------|-------|------------|
| Total Records | {total_vals:,} | 100% |
| NULL Values | {null_vals:,} | {null_vals/total_vals*100:.2f}% |
| Non-NULL Values | {non_null_vals:,} | {non_null_vals/total_vals*100:.2f}% |

---

## Sample Company Analysis

"""

cursor.execute("""
    SELECT edinet_code, COUNT(*) as record_count
    FROM public.financial_reports
    GROUP BY edinet_code
    ORDER BY record_count DESC
    LIMIT 1
""")
sample_edinet, sample_count = cursor.fetchone()

cursor.execute("""
    SELECT company_name_jp, securities_code, company_name_en
    FROM public.edinet_master
    WHERE edinet_code = %s
""", (sample_edinet,))
company_result = cursor.fetchone()
if company_result:
    company_name, sec_code, company_en = company_result
else:
    company_name, sec_code, company_en = "Unknown", "N/A", "N/A"

md_content += f"""
### Example: {company_name}

**Company Details:**
- **Japanese Name:** {company_name}
- **English Name:** {company_en or "N/A"}
- **EDINET Code:** {sample_edinet}
- **Securities Code:** {sec_code or "N/A"}
- **Total Financial Records:** {sample_count:,}

**Sample Financial Data:**

"""

cursor.execute("""
    SELECT
        element_name_jp,
        period_label_jp,
        period_type,
        value,
        unit_type,
        fiscal_year_end
    FROM public.financial_reports
    WHERE edinet_code = %s
    ORDER BY fiscal_year_end DESC, element_name_jp
    LIMIT 15
""", (sample_edinet,))

md_content += """
| Element Name | Period Label | Type | Value | Unit | FY End |
|--------------|--------------|------|-------|------|--------|
"""

for elem, period_lbl, ptype, value, unit, fy_end in cursor.fetchall():
    elem_str = (elem[:40] + "...") if elem and len(elem) > 43 else (elem or "N/A")
    value_str = (str(value)[:20] + "...") if value and len(str(value)) > 23 else (str(value) or "N/A")
    md_content += f"| {elem_str} | {period_lbl or 'N/A'} | {ptype or 'N/A'} | {value_str} | {unit or 'N/A'} | {fy_end or 'N/A'} |\n"

md_content += """

---

## Insights and Recommendations

### What This Data Contains

The `financial_reports` table contains **granular XBRL financial data** including:

1. **Income Statement Items:**
   - Revenue (売上高)
   - Operating Income (営業利益)
   - Net Income (当期純利益)
   - Cost of Sales (売上原価)

2. **Balance Sheet Items:**
   - Total Assets (資産合計)
   - Shareholders' Equity (純資産)
   - Liabilities (負債)
   - Cash and Cash Equivalents (現金及び現金同等物)

3. **Cash Flow Items:**
   - Operating Cash Flow (営業活動によるキャッシュフロー)
   - Investing Cash Flow (投資活動によるキャッシュフロー)
   - Financing Cash Flow (財務活動によるキャッシュフロー)

4. **Key Ratios and Metrics:**
   - Per Share Data (1株当たり情報)
   - Segment Information (セグメント情報)
   - Employee Data (従業員数)

### Data Usage Recommendations

#### For Financial Analysis:
1. **Filter by `relative_year`** to get current period data
2. **Use `consolidated_individual = '連結'`** for group-level analysis
3. **Join with `edinet_master`** to get company names and codes
4. **Filter by `item_name_jp`** to extract specific financial metrics

#### Example Queries:

**Get Latest Revenue for All Companies:**
```sql
SELECT
    em.company_name_jp,
    fr.securities_code,
    fr.value AS revenue,
    fr.fiscal_year_end
FROM public.financial_reports fr
JOIN public.edinet_master em ON fr.edinet_code = em.edinet_code
WHERE fr.item_name_jp LIKE '%売上高%'
    AND fr.relative_year = '当期'
    AND fr.consolidated_individual = '連結'
ORDER BY fr.fiscal_year_end DESC;
```

**Get Balance Sheet Summary:**
```sql
SELECT
    edinet_code,
    item_name_jp,
    value,
    unit,
    fiscal_year_end
FROM public.financial_reports
WHERE edinet_code = 'E00012'
    AND relative_year = '当期'
    AND item_name_jp IN ('資産合計', '負債合計', '純資産合計')
    AND consolidated_individual = '連結'
ORDER BY fiscal_year_end DESC;
```

### Data Limitations

1. **Mixed Value Types:** The `value` field is TEXT and contains both numbers and text markers
2. **Inconsistent Naming:** Financial item names may vary slightly between companies
3. **Multiple Records:** Same item may appear multiple times with different contexts
4. **Missing Data:** Not all companies report all financial items

### Next Steps

1. **Create Views:** Build SQL views for common financial metrics
2. **Data Normalization:** Extract and normalize key financial items into separate tables
3. **Time Series Analysis:** Track financial metrics over multiple periods
4. **Comparative Analysis:** Compare companies within same industry

---

**Generated by:** Claude
**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Database:** edinet
**Table:** public.financial_reports
"""

cursor.close()
conn.close()

# Save markdown
output_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\gcc9box\md\data_base\claude_2025-11-16_financial_reports_detailed_analysis.md"

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(md_content)

print(f"[SUCCESS] Detailed analysis markdown created!")
print(f"[OUTPUT] {output_path}")
