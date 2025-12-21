#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify import results
"""

import psycopg2
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

print('='*80)
print('IMPORT VERIFICATION')
print('='*80)

# Check main table
cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking')
current_count = cursor.fetchone()[0]
print(f'\n✅ Main table (excel.roic_wacc_ranking): {current_count:,} records')

# Check history table
cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking_history')
history_count = cursor.fetchone()[0]
print(f'✅ History table (excel.roic_wacc_ranking_history): {history_count:,} records')

# Check snapshot dates
cursor.execute('SELECT DISTINCT snapshot_date FROM excel.roic_wacc_ranking_history ORDER BY snapshot_date')
snapshots = cursor.fetchall()
print(f'\n📅 History Snapshots ({len(snapshots)}):')
for snap in snapshots:
    cursor.execute('SELECT COUNT(*) FROM excel.roic_wacc_ranking_history WHERE snapshot_date = %s', (snap[0],))
    count = cursor.fetchone()[0]
    print(f'  - {snap[0]}: {count:,} records')

# Sample data
print('\n' + '='*80)
print('SAMPLE DATA (Top 10 by ranking):')
print('='*80)
cursor.execute('''
    SELECT securities_code, company_name, ranking, lean_roic, wacc, upside
    FROM excel.roic_wacc_ranking
    WHERE ranking IS NOT NULL
    ORDER BY ranking
    LIMIT 10
''')
samples = cursor.fetchall()
for i, row in enumerate(samples, 1):
    print(f'{i}. [{row[0]}] {row[1]}')
    print(f'   Ranking: {row[2]} | ROIC: {row[3]:.4f} | WACC: {row[4]:.4f} | Upside: {row[5]:.2f}')

print('\n' + '='*80)
print('✅ IMPORT AND HISTORY SETUP COMPLETE!')
print('='*80)
print('\nYou can now query:')
print('  - SELECT * FROM excel.roic_wacc_ranking')
print('  - SELECT * FROM excel.roic_wacc_ranking_history')

conn.close()
