#!/usr/bin/env python3
"""
Batch Import Script for Target Companies
Created: 2025-10-29
Purpose: Import all missing target companies from company_code.csv to public schema
"""

import psycopg2
from pathlib import Path
import re
import csv
from datetime import datetime
import traceback
import sys

def get_missing_companies():
    """Get list of companies that need to be imported"""
    # Read target company codes
    target_file = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\company_code.csv")
    target_codes = set()
    with open(target_file, 'r', encoding='utf-8') as f:
        for line in f:
            code = line.strip()
            if code and not code.startswith('#'):
                target_codes.add(code)

    # Connect to get list of companies already with data
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        database='edinet',
        user='postgres',
        password='SecurePassword123!'
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT c.securities_code
        FROM public.companies c
        INNER JOIN public.financial_reports fr ON c.edinet_code = fr.edinet_code
        WHERE c.securities_code IS NOT NULL
    """)
    already_imported = set(str(row[0]) for row in cursor.fetchall())
    conn.close()

    # Return missing companies
    return target_codes - already_imported

def find_csv_files_for_companies(missing_companies):
    """Find CSV files for missing companies"""
    UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

    csv_files = []
    for dir_path in UNZIP_DIR.iterdir():
        if dir_path.is_dir():
            # Extract securities code from directory name
            dir_name = dir_path.name
            match = re.match(r'^(\d+[A-Z]?)_', dir_name)
            if match:
                sec_code = match.group(1)
                if sec_code in missing_companies:
                    # Check if main CSV exists
                    csv_dir = dir_path / 'XBRL_TO_CSV'
                    if csv_dir.exists():
                        main_csvs = list(csv_dir.glob('jpcrp030000-asr-001_*.csv'))
                        if main_csvs:
                            csv_files.append({
                                'securities_code': sec_code,
                                'csv_path': main_csvs[0],
                                'dir_name': dir_name
                            })

    return csv_files

def extract_info_from_csv(csv_path):
    """Extract company info and financial data from CSV"""
    # Extract info from filename
    filename = csv_path.name
    match = re.match(r'jpcrp030000-asr-001_([A-Z0-9]+)-\d+_(\d{4}-\d{2}-\d{2})_\d+_(\d{4}-\d{2}-\d{2})\.csv', filename)

    if match:
        edinet_code = match.group(1)
        fiscal_year_end = match.group(2)
        submission_date = match.group(3)
    else:
        raise ValueError(f"Cannot parse filename: {filename}")

    # Read CSV and extract company names
    company_name = None
    company_name_en = None
    records = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
            # Try to extract company name
            if not company_name and '提出者名' in row.get('要素名', ''):
                company_name = row.get('値', '')
            elif not company_name_en and 'CompanyNameInEnglish' in row.get('要素ID', ''):
                company_name_en = row.get('値', '')

    # If no Japanese name found, try alternate fields
    if not company_name:
        for row in records:
            if 'CurrentCompanyName' in row.get('要素ID', ''):
                company_name = row.get('値', '')
                break

    return {
        'edinet_code': edinet_code,
        'fiscal_year_end': fiscal_year_end,
        'submission_date': submission_date,
        'company_name': company_name or 'Unknown',
        'company_name_en': company_name_en,
        'records': records
    }

def import_company_data(conn, securities_code, csv_info, data):
    """Import company and financial data to database"""
    cursor = conn.cursor()

    try:
        # Insert or update company
        cursor.execute("""
            INSERT INTO public.companies (edinet_code, company_name, company_name_en, securities_code, created_at, updated_at)
            VALUES (%s, %s, %s, %s, NOW(), NOW())
            ON CONFLICT (edinet_code) DO UPDATE SET
                company_name = EXCLUDED.company_name,
                company_name_en = EXCLUDED.company_name_en,
                securities_code = EXCLUDED.securities_code,
                updated_at = NOW()
        """, (data['edinet_code'], data['company_name'], data['company_name_en'], securities_code))

        # Delete existing financial reports for this company and fiscal year
        cursor.execute("""
            DELETE FROM public.financial_reports
            WHERE edinet_code = %s AND fiscal_year_end = %s
        """, (data['edinet_code'], data['fiscal_year_end']))

        # Insert financial records
        for row in data['records']:
            cursor.execute("""
                INSERT INTO public.financial_reports (
                    edinet_code, fiscal_year_end, submission_date,
                    element_id, element_name_jp, period_type, period_label_jp,
                    context_ref, unit_ref, unit_type, decimals, value,
                    created_at, updated_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
                )
            """, (
                data['edinet_code'],
                data['fiscal_year_end'],
                data['submission_date'],
                row.get('要素ID', ''),
                row.get('要素名', ''),
                row.get('相対年度', ''),
                row.get('期間・時点', ''),
                row.get('コンテキストID', ''),
                row.get('単位ID', ''),
                row.get('単位', ''),
                row.get('小数桁数', ''),
                row.get('値', '')
            ))

        conn.commit()
        return True, len(data['records'])

    except Exception as e:
        conn.rollback()
        return False, str(e)

def main():
    print("="*80)
    print("BATCH IMPORT FOR TARGET COMPANIES")
    print("="*80)
    print(f"Started at: {datetime.now()}")

    # Get missing companies
    print("\n1. Getting list of missing companies...")
    missing_companies = get_missing_companies()
    print(f"   Found {len(missing_companies)} companies to import")

    # Find CSV files
    print("\n2. Finding CSV files...")
    csv_files = find_csv_files_for_companies(missing_companies)
    print(f"   Found {len(csv_files)} CSV files ready for import")

    if not csv_files:
        print("\nNo CSV files found for import!")
        return

    # Ask for confirmation or limit
    print(f"\nReady to import {len(csv_files)} companies.")
    response = input("Enter number to import (or 'all' for all, 'q' to quit): ")

    if response.lower() == 'q':
        print("Import cancelled.")
        return
    elif response.lower() == 'all':
        files_to_import = csv_files
    else:
        try:
            limit = int(response)
            files_to_import = csv_files[:limit]
        except ValueError:
            print("Invalid input. Importing first 10 companies.")
            files_to_import = csv_files[:10]

    # Connect to database
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        database='edinet',
        user='postgres',
        password='SecurePassword123!'
    )

    # Import each file
    print(f"\n3. Starting import of {len(files_to_import)} companies...")
    success_count = 0
    error_count = 0
    total_records = 0

    for i, csv_info in enumerate(files_to_import, 1):
        print(f"\n[{i}/{len(files_to_import)}] Processing {csv_info['securities_code']}...")
        print(f"    CSV: {csv_info['csv_path'].name}")

        try:
            # Extract data from CSV
            data = extract_info_from_csv(csv_info['csv_path'])
            print(f"    Company: {data['company_name']}")
            print(f"    Records: {len(data['records'])}")

            # Import to database
            success, result = import_company_data(
                conn,
                csv_info['securities_code'],
                csv_info,
                data
            )

            if success:
                success_count += 1
                total_records += result
                print(f"    ✓ Imported {result} records")
            else:
                error_count += 1
                print(f"    ✗ Error: {result}")

        except Exception as e:
            error_count += 1
            print(f"    ✗ Error: {str(e)}")
            traceback.print_exc()

        # Progress report every 10 companies
        if i % 10 == 0:
            print(f"\n--- Progress: {i}/{len(files_to_import)} ({i/len(files_to_import)*100:.1f}%) ---")
            print(f"    Success: {success_count}, Errors: {error_count}, Records: {total_records:,}")

    conn.close()

    # Final report
    print("\n" + "="*80)
    print("IMPORT COMPLETE")
    print("="*80)
    print(f"Successfully imported: {success_count} companies")
    print(f"Failed: {error_count} companies")
    print(f"Total records imported: {total_records:,}")
    print(f"Completed at: {datetime.now()}")
    print("="*80)

if __name__ == "__main__":
    main()