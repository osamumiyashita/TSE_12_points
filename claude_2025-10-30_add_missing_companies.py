#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Add missing companies to edinet_master from CSV files
"""
import pandas as pd
from pathlib import Path
import psycopg2
import sys
import io

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Connect to database
conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='edinet',
    user='postgres',
    password='SecurePassword123!'
)
cursor = conn.cursor()

print('='*80)
print('ADDING MISSING COMPANIES TO EDINET_MASTER')
print('='*80)

BASE_DIR = Path(r'G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking')
UNZIP_DIR = BASE_DIR / 'edinet_downloads' / 'unzip'

# Missing companies
missing_companies = [
    ('E33577', '6564', '6564_E33577_yuho_2025-06'),
    ('E35797', '9223', '9223_E35797_yuho_2025-06')
]

for edinet_code, securities_code, dirname in missing_companies:
    print(f'\n{edinet_code} (Securities: {securities_code})')
    print('-' * 60)

    # Find CSV file
    company_dir = UNZIP_DIR / dirname / 'XBRL_TO_CSV'
    csv_files = list(company_dir.glob(f'jpcrp030000-asr-001_{edinet_code}-*.csv'))

    if csv_files:
        csv_file = csv_files[0]
        print(f'  Reading: {csv_file.name}')

        # Read CSV
        df = pd.read_csv(csv_file, encoding='utf-16', sep='\t', dtype=str, low_memory=False)

        # Extract company names
        company_name_jp = None
        company_name_en = None

        # Try to find company name in Japanese
        jp_rows = df[df['要素名・日本語'].str.contains('会社名|提出会社名', na=False)]
        if not jp_rows.empty:
            company_name_jp = jp_rows.iloc[0]['値'] if '値' in jp_rows.columns else None

        # Try to find company name in English
        en_rows = df[df['要素名・英語'].str.contains('CompanyName|SubmitterName', na=False, case=False)]
        if not en_rows.empty:
            company_name_en = en_rows.iloc[0]['値'] if '値' in en_rows.columns else None

        print(f'  Company (JP): {company_name_jp}')
        print(f'  Company (EN): {company_name_en}')

        # Insert into edinet_master
        cursor.execute('''
            INSERT INTO public.edinet_master (
                edinet_code,
                securities_code,
                company_name_jp,
                company_name_en,
                created_at,
                updated_at
            ) VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ON CONFLICT (edinet_code) DO NOTHING
        ''', (edinet_code, securities_code, company_name_jp, company_name_en))

        conn.commit()
        print(f'  OK - Added to edinet_master')
    else:
        print(f'  ERROR - CSV file not found')

print('\n' + '='*80)
print('VERIFICATION')
print('='*80)

# Verify insertions
for edinet_code, securities_code, dirname in missing_companies:
    cursor.execute('SELECT company_name_jp, securities_code FROM public.edinet_master WHERE edinet_code = %s', (edinet_code,))
    result = cursor.fetchone()
    if result:
        print(f'OK - {edinet_code}: {result[0]} (Securities: {result[1]})')
    else:
        print(f'ERROR - {edinet_code}: NOT FOUND')

print('='*80)
conn.close()
