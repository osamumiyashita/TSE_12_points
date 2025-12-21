import psycopg2
conn = psycopg2.connect(host="localhost", port=5432, database="edinet", user="postgres", password="SecurePassword123!")
cur = conn.cursor()

# Check edinet_master columns
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='edinet_master' ORDER BY ordinal_position")
print("edinet_master columns:")
for row in cur.fetchall():
    print(f"  {row[0]}")

# Check sample data
cur.execute("SELECT * FROM edinet_master LIMIT 1")
print("\nSample row:")
cols = [desc[0] for desc in cur.description]
row = cur.fetchone()
for col, val in zip(cols, row):
    print(f"  {col}: {val}")

cur.close()
conn.close()
