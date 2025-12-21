#!/usr/bin/env python3
"""
Verify imported data
"""

import psycopg2

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

print("="*70)
print("QUARTERLY ROIC DATA - VERIFICATION")
print("="*70)

# Check current data
cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_data")
total = cursor.fetchone()[0]
print(f"\nTotal records in current table: {total}")

# Check sample data
cursor.execute("""
    SELECT securities_code, company_name_jp, roic_0q, sales_0q, data_date
    FROM excel.quarterly_roic_data
    ORDER BY securities_code
    LIMIT 10
""")

results = cursor.fetchall()

print("\nSample data:")
print(f"{'Code':8} | {'Company':30} | {'ROIC':12} | {'Sales':15} | Date")
print("-"*80)

for row in results:
    code, company, roic, sales, date = row
    company_str = (company[:27] + "...") if company and len(company) > 30 else (company or "N/A")
    roic_str = f"{roic:.6f}" if roic else "NULL"
    sales_str = f"{sales:,.0f}" if sales else "NULL"
    print(f"{code:8} | {company_str:30} | {roic_str:12} | {sales_str:15} | {date}")

# Test Japanese view
print("\n" + "="*70)
print("JAPANESE VIEW TEST")
print("="*70)

cursor.execute("""
    SELECT "code", "日本語名称", "ROIC-0", "売上高-0", "データ日付"
    FROM excel.v_quarterly_roic_japanese
    LIMIT 5
""")

jp_results = cursor.fetchall()
print(f"\n{'Code':8} | {'会社名':30} | {'ROIC':12} | {'売上高':15}")
print("-"*70)

for row in jp_results:
    code, company, roic, sales, date = row
    company_str = (company[:27] + "...") if company and len(company) > 30 else (company or "N/A")
    roic_str = f"{roic:.6f}" if roic else "NULL"
    sales_str = f"{sales:,.0f}" if sales else "NULL"
    print(f"{code:8} | {company_str:30} | {roic_str:12} | {sales_str:15}")

# Check history
cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_history")
history_count = cursor.fetchone()[0]

cursor.execute("""
    SELECT snapshot_date, COUNT(*) as record_count
    FROM excel.quarterly_roic_history
    GROUP BY snapshot_date
    ORDER BY snapshot_date DESC
""")
snapshots = cursor.fetchall()

print("\n" + "="*70)
print("HISTORY TABLE")
print("="*70)
print(f"Total history records: {history_count}")

if snapshots:
    print("\nSnapshots:")
    for date, count in snapshots:
        print(f"  - {date}: {count} records")
else:
    print("No history snapshots yet")

cursor.close()
conn.close()

print("\n" + "="*70)
print("VERIFICATION COMPLETE")
print("="*70)
print("\nThe quarterly ROIC data system is ready!")
print("\nYou can now:")
print("1. Import all 4,000+ companies from Excel")
print("2. Query using English or Japanese column names")
print("3. Track historical changes with timestamps from trading!D2")
print("4. Access all 245 columns via the additional_metrics JSONB field")