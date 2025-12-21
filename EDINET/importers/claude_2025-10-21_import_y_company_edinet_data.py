#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Y Company (E27615) Financial Data Import Script
Created: 2025-10-21
Purpose: Import Y Company's EDINET financial data from 2016-2025 into PostgreSQL
Company: Y社 (EDINET Code: E27615)
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
import os
import sys
import io
import re
import glob
from pathlib import Path

# Set stdout encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ============================================
# CONFIGURATION
# ============================================

# Company Information for Y Company
COMPANY_EDINET_CODE = "E27615"
COMPANY_NAME_JP = "Y社"  # Will be extracted from CSV
COMPANY_NAME_EN = "Y Company"  # Placeholder
COMPANY_SECURITIES_CODE = ""  # Will be extracted from CSV

# Base directory containing CSV files
BASE_DIR = r"G:\Dropbox\M&A\Y社買収_S社_2025-10-17\04.開示資料\有報"

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# ============================================
# FUNCTIONS
# ============================================

def extract_file_metadata(filename):
    """Extract metadata from EDINET CSV filename"""
    # Pattern: jpcrp030000-asr-001_E27615-000_2025-03-31_01_2025-06-24.csv
    pattern = r"jpcrp.*?_([A-Z]\d+)-\d+_(\d{4}-\d{2}-\d{2})_\d+_(\d{4}-\d{2}-\d{2})\.csv"
    match = re.search(pattern, filename)

    if match:
        return {
            "edinet_code": match.group(1),
            "fiscal_year_end": match.group(2),
            "submission_date": match.group(3)
        }
    return None

def read_csv_with_encoding_detection(filepath):
    """Try different encodings to read the CSV file"""
    encodings = ['utf-16-le', 'utf-16', 'utf-16-be', 'utf-8-sig', 'shift-jis', 'cp932', 'utf-8']

    for encoding in encodings:
        try:
            df = pd.read_csv(filepath, encoding=encoding, sep='\t', low_memory=False)
            print(f"  ✓ Successfully read CSV with encoding: {encoding}")
            return df
        except Exception as e:
            continue

    raise ValueError(f"Could not read file with any encoding: {filepath}")

def clean_column_names(df):
    """Clean and standardize column names"""
    # Standard column mapping for EDINET CSV files
    column_mapping = {
        '要素ID': 'element_id',
        '要素名': 'element_name_jp',
        'コンテキストID': 'context_ref',
        '相対年度': 'period_type',
        '連結・個別': 'consolidation_type',
        '期間・時点': 'period_label_jp',
        'ユニットID': 'unit_ref',
        '単位': 'unit_type',
        '値': 'value'
    }

    # Try to map columns
    new_columns = []
    for col in df.columns:
        # Remove any mojibake characters and try to match
        clean_col = ''.join(filter(lambda x: x.isprintable(), col))
        mapped = False
        for jp_name, en_name in column_mapping.items():
            if jp_name in col or jp_name in clean_col:
                new_columns.append(en_name)
                mapped = True
                break
        if not mapped:
            # Use original column name if no mapping found
            new_columns.append(col)

    df.columns = new_columns
    return df

def clean_data(df):
    """Clean and prepare data for database insertion"""
    # Replace NaN with None for proper NULL handling
    df = df.where(pd.notnull(df), None)

    # Clean text fields
    text_columns = ['element_id', 'element_name_jp', 'period_type', 'period_label_jp',
                    'context_ref', 'unit_ref', 'unit_type', 'value', 'consolidation_type']

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].astype(str) if df[col].notna().any() else df[col]
            df[col] = df[col].replace('nan', None)
            df[col] = df[col].replace('None', None)

    return df

def ensure_tables_exist(cursor):
    """Create necessary tables if they don't exist"""

    # Create companies table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            edinet_code VARCHAR(10) PRIMARY KEY,
            company_name VARCHAR(255),
            company_name_en VARCHAR(255),
            securities_code VARCHAR(10),
            industry VARCHAR(100),
            listing_market VARCHAR(50),
            fiscal_year_end VARCHAR(10),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Check if consolidation_type column exists
    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name='financial_reports'
        AND column_name='consolidation_type';
    """)

    if not cursor.fetchone():
        # Add consolidation_type column if it doesn't exist
        cursor.execute("""
            ALTER TABLE financial_reports
            ADD COLUMN IF NOT EXISTS consolidation_type VARCHAR(50);
        """)
        print("  ✓ Added consolidation_type column to financial_reports table")

    # Create financial_reports table (modified to include all columns)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financial_reports (
            id SERIAL PRIMARY KEY,
            edinet_code VARCHAR(10) REFERENCES companies(edinet_code),
            fiscal_year_end DATE,
            submission_date DATE,
            element_id TEXT,
            element_name_jp TEXT,
            context_ref TEXT,
            period_type VARCHAR(50),
            consolidation_type VARCHAR(50),
            period_label_jp TEXT,
            unit_ref VARCHAR(50),
            unit_type VARCHAR(50),
            value TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(edinet_code, fiscal_year_end, element_id, context_ref)
        );
    """)

    # Create index for faster queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_financial_reports_edinet_fiscal
        ON financial_reports(edinet_code, fiscal_year_end);
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_financial_reports_element
        ON financial_reports(element_id);
    """)

    print("✓ Database tables verified/created")

def extract_company_info(df, edinet_code):
    """Extract company information from the dataframe"""
    # Try to find company name from various possible elements
    company_name_elements = [
        'jpdei_cor:FilerNameInJapaneseDEI',
        'jpdei_cor:CompanyNameInJapaneseDEI',
        'jpdei_cor:EntityNameJpDEI'
    ]

    company_name = None
    securities_code = None

    for element in company_name_elements:
        name_row = df[df['element_id'] == element]
        if not name_row.empty and 'value' in name_row.columns:
            company_name = name_row['value'].iloc[0]
            if company_name and company_name != 'None':
                break

    # Try to find securities code
    code_elements = [
        'jpdei_cor:SecurityCodeDEI',
        'jpdei_cor:SecuritiesCodeDEI'
    ]

    for element in code_elements:
        code_row = df[df['element_id'] == element]
        if not code_row.empty and 'value' in code_row.columns:
            code = code_row['value'].iloc[0]
            if code and code != 'None':
                # Extract only numeric part (first 4 digits typically)
                securities_code = re.findall(r'\d{4}', str(code))
                if securities_code:
                    securities_code = securities_code[0]
                    break

    return company_name, securities_code

def insert_or_update_company(cursor, edinet_code, company_name, securities_code):
    """Insert or update company information"""
    # Check if company exists
    cursor.execute("""
        SELECT company_name, securities_code
        FROM companies
        WHERE edinet_code = %s;
    """, (edinet_code,))

    existing = cursor.fetchone()

    if existing:
        # Update if we have better information
        if (company_name and company_name != existing[0]) or \
           (securities_code and securities_code != existing[1]):
            cursor.execute("""
                UPDATE companies
                SET company_name = COALESCE(%s, company_name),
                    securities_code = COALESCE(%s, securities_code),
                    updated_at = CURRENT_TIMESTAMP
                WHERE edinet_code = %s;
            """, (company_name, securities_code, edinet_code))
            print(f"  ✓ Updated company: {company_name or existing[0]} ({securities_code or existing[1]})")
    else:
        # Insert new company
        cursor.execute("""
            INSERT INTO companies (edinet_code, company_name, securities_code)
            VALUES (%s, %s, %s)
            ON CONFLICT (edinet_code) DO NOTHING;
        """, (edinet_code, company_name or f"Company {edinet_code}", securities_code))
        print(f"  ✓ Added new company: {company_name} ({securities_code})")

def import_financial_data():
    """Main import function"""
    print("=" * 80)
    print("Y COMPANY (E27615) FINANCIAL DATA IMPORT")
    print("=" * 80)
    print(f"Import Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Connect to database
    print("🔗 DATABASE CONNECTION")
    print("-" * 40)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✓ Connected to PostgreSQL database")
    except Exception as e:
        print(f"✗ Failed to connect to database: {e}")
        return

    # Ensure tables exist
    ensure_tables_exist(cursor)
    conn.commit()

    # Find all CSV files
    print()
    print("📁 FINDING CSV FILES")
    print("-" * 40)

    csv_pattern = os.path.join(BASE_DIR, "Csv_Search_*/XBRL_TO_CSV/jpcrp030000*.csv")
    csv_files = sorted(glob.glob(csv_pattern))

    print(f"Found {len(csv_files)} CSV files to import")
    for file in csv_files:
        metadata = extract_file_metadata(file)
        if metadata:
            print(f"  - {os.path.basename(file)}")
            print(f"    Fiscal Year: {metadata['fiscal_year_end'][:4]}, Submitted: {metadata['submission_date']}")

    # Process each CSV file
    print()
    print("📊 IMPORTING DATA")
    print("-" * 40)

    total_records = 0
    company_name = None
    securities_code = None

    for csv_file in csv_files:
        print(f"\nProcessing: {os.path.basename(csv_file)}")

        # Extract metadata
        metadata = extract_file_metadata(csv_file)
        if not metadata:
            print("  ⚠ Could not extract metadata, skipping...")
            continue

        # Read CSV file
        try:
            df = read_csv_with_encoding_detection(csv_file)
            df = clean_column_names(df)
            df = clean_data(df)
            print(f"  ✓ Read {len(df)} rows")
        except Exception as e:
            print(f"  ✗ Failed to read file: {e}")
            continue

        # Extract company information if not already found
        if not company_name or not securities_code:
            extracted_name, extracted_code = extract_company_info(df, metadata['edinet_code'])
            if extracted_name:
                company_name = extracted_name
            if extracted_code:
                securities_code = extracted_code

        # Check if data already exists
        cursor.execute("""
            SELECT COUNT(*) FROM financial_reports
            WHERE edinet_code = %s AND fiscal_year_end = %s;
        """, (metadata['edinet_code'], metadata['fiscal_year_end']))

        existing_count = cursor.fetchone()[0]
        if existing_count > 0:
            print(f"  ⚠ Data already exists for fiscal year {metadata['fiscal_year_end']} ({existing_count} records)")
            # Delete existing data to replace with new
            cursor.execute("""
                DELETE FROM financial_reports
                WHERE edinet_code = %s AND fiscal_year_end = %s;
            """, (metadata['edinet_code'], metadata['fiscal_year_end']))
            print(f"  ✓ Deleted {cursor.rowcount} existing records")

        # Prepare data for insertion
        records = []
        for _, row in df.iterrows():
            record = (
                metadata['edinet_code'],
                metadata['fiscal_year_end'],
                metadata['submission_date'],
                row.get('element_id'),
                row.get('element_name_jp'),
                row.get('context_ref'),
                row.get('period_type'),
                row.get('consolidation_type'),
                row.get('period_label_jp'),
                row.get('unit_ref'),
                row.get('unit_type'),
                str(row.get('value')) if row.get('value') is not None else None
            )
            records.append(record)

        # Insert data in batches
        try:
            # Use simple INSERT without ON CONFLICT since the constraint may not exist
            insert_query = """
                INSERT INTO financial_reports (
                    edinet_code, fiscal_year_end, submission_date,
                    element_id, element_name_jp, context_ref,
                    period_type, consolidation_type, period_label_jp,
                    unit_ref, unit_type, value
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """

            execute_batch(cursor, insert_query, records, page_size=1000)
            conn.commit()
            print(f"  ✓ Imported {len(records)} records")
            total_records += len(records)
        except Exception as e:
            print(f"  ✗ Failed to insert data: {e}")
            conn.rollback()

    # Insert or update company information
    print()
    print("🏢 UPDATING COMPANY INFORMATION")
    print("-" * 40)
    insert_or_update_company(cursor, COMPANY_EDINET_CODE, company_name, securities_code)
    conn.commit()

    # Summary statistics
    print()
    print("📈 IMPORT SUMMARY")
    print("-" * 40)

    cursor.execute("""
        SELECT
            COUNT(DISTINCT fiscal_year_end) as fiscal_years,
            COUNT(*) as total_records,
            MIN(fiscal_year_end) as earliest_year,
            MAX(fiscal_year_end) as latest_year
        FROM financial_reports
        WHERE edinet_code = %s;
    """, (COMPANY_EDINET_CODE,))

    stats = cursor.fetchone()
    if stats:
        print(f"Company: {company_name or 'Y Company'} ({COMPANY_EDINET_CODE})")
        if securities_code:
            print(f"Securities Code: {securities_code}")
        print(f"Fiscal Years: {stats[0]}")
        print(f"Total Records in Database: {stats[1]:,}")
        if stats[2] and stats[3]:
            print(f"Period Covered: {stats[2]} to {stats[3]}")
        print(f"Records Imported in This Session: {total_records:,}")
    else:
        print(f"No data found for {COMPANY_EDINET_CODE}")

    # Sample data verification
    print()
    print("📋 SAMPLE DATA VERIFICATION")
    print("-" * 40)

    try:
        cursor.execute("""
            SELECT element_name_jp, fiscal_year_end, value
            FROM financial_reports
            WHERE edinet_code = %s
            AND element_id LIKE '%Revenue%'
            AND value IS NOT NULL
            ORDER BY fiscal_year_end DESC
            LIMIT 5;
        """, (COMPANY_EDINET_CODE,))

        sample_data = cursor.fetchall()
        if sample_data:
            print("Recent Revenue Data:")
            for row in sample_data:
                if len(row) >= 3:
                    print(f"  - {row[1]}: {str(row[0])[:30]}... = {row[2]}")
        else:
            print("No revenue data found in the database yet")
    except Exception as e:
        print(f"Could not retrieve sample data: {e}")

    # Close connection
    cursor.close()
    conn.close()
    print()
    print("✅ Import completed successfully!")
    print("=" * 80)

if __name__ == "__main__":
    import_financial_data()