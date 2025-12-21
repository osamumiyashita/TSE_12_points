import psycopg2

conn = psycopg2.connect(host="localhost", port=5432, database="edinet", user="postgres", password="SecurePassword123!")
cur = conn.cursor()

# Check what fiscal years exist for company 2164
cur.execute("""
    SELECT DISTINCT em.fiscal_year_end, COUNT(*) as record_count
    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE em.securities_code = '2164'
    GROUP BY em.fiscal_year_end
    ORDER BY em.fiscal_year_end DESC
""")

print("Available fiscal years for company 2164:")
for fy, count in cur.fetchall():
    print(f"  {fy}: {count} records")

# Check period types
cur.execute("""
    SELECT DISTINCT fr.period_type, COUNT(*)
    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE em.securities_code = '2164'
    GROUP BY fr.period_type
    ORDER BY COUNT(*) DESC
    LIMIT 10
""")

print("\nPeriod types:")
for pt, count in cur.fetchall():
    print(f"  {pt}: {count}")

cur.close()
conn.close()
