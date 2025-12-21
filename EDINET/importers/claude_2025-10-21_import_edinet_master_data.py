#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Code Master Data Import Script
Created: 2025-10-21
Purpose: Import EDINET code master list (EdinetcodeDlInfo) into PostgreSQL database
Source: EDINET API downloaded master file
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
import os
import sys
import io
import re

# Set stdout encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ============================================
# CONFIGURATION
# ============================================

# CSV file path
CSV_FILE_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL\code\EdinetcodeDlInfo_2025-10-21.csv"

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

def create_edinet_master_table(cursor):
    """Create or update the EDINET master table"""

    # Create edinet_master table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS edinet_master (
            edinet_code VARCHAR(10) PRIMARY KEY,
            submitter_type VARCHAR(50),           -- 提出者種別
            listing_status VARCHAR(20),           -- 上場区分
            consolidation_flag VARCHAR(10),       -- 連結の有無
            capital_amount BIGINT,                -- 資本金 (in millions)
            fiscal_year_end VARCHAR(20),          -- 決算日
            company_name_jp VARCHAR(255),         -- 提出者名（日本語）
            company_name_en VARCHAR(255),         -- 提出者名（英字）
            company_name_kana VARCHAR(255),       -- 提出者名（ヨミ）
            address VARCHAR(500),                 -- 所在地
            industry_type VARCHAR(100),           -- 提出者業種
            securities_code VARCHAR(10),          -- 証券コード
            corporate_number VARCHAR(20),         -- 提出者法人番号
            download_date DATE,                   -- データ取得日
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Create indexes for better query performance
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_edinet_master_securities_code
        ON edinet_master(securities_code);
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_edinet_master_company_name
        ON edinet_master(company_name_jp);
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_edinet_master_listing
        ON edinet_master(listing_status);
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_edinet_master_industry
        ON edinet_master(industry_type);
    """)

    print("✓ EDINET master table structure verified/created")

def clean_capital_amount(value):
    """Clean and convert capital amount to integer (in millions)"""
    if pd.isna(value) or value == '' or value == 'nan':
        return None

    # Convert to string and remove any non-numeric characters except periods
    value_str = str(value).strip()

    # If it's already a number, return it
    try:
        num = float(value_str)
        # Check if it's within PostgreSQL bigint range
        if num > 9223372036854775807:  # Max bigint value
            return 9223372036854775807
        elif num < -9223372036854775808:  # Min bigint value
            return -9223372036854775808
        else:
            return int(num)
    except:
        return None

def clean_securities_code(value):
    """Clean securities code to extract only the 4-digit code"""
    if pd.isna(value) or value == '' or value == 'nan':
        return None

    # Convert to string and extract digits
    value_str = str(value).strip()

    # Remove decimal point if present (from float conversion)
    if '.' in value_str:
        value_str = value_str.split('.')[0]

    # Extract first 4-5 digits
    matches = re.findall(r'\d{4,5}', value_str)
    if matches:
        code = matches[0]
        # If it's 5 digits and ends with 0, remove the trailing 0
        if len(code) == 5 and code.endswith('0'):
            code = code[:4]
        return code

    return None

def clean_text_field(value):
    """Clean text fields"""
    if pd.isna(value) or value == 'nan' or value == 'None':
        return None
    return str(value).strip()

def clean_corporate_number(value):
    """Clean corporate number (13-digit number stored as text)"""
    if pd.isna(value) or value == '' or value == 'nan':
        return None

    # Convert to string
    value_str = str(value).strip()

    # Remove decimal point if present (from float conversion)
    if '.' in value_str:
        value_str = value_str.split('.')[0]

    # Check if it's a valid corporate number (should be 13 digits)
    if value_str.isdigit() and len(value_str) == 13:
        return value_str

    return None

def import_edinet_master():
    """Main import function for EDINET master data"""
    print("=" * 80)
    print("EDINET CODE MASTER DATA IMPORT")
    print("=" * 80)
    print(f"Import Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Check if file exists
    if not os.path.exists(CSV_FILE_PATH):
        print(f"❌ File not found: {CSV_FILE_PATH}")
        return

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

    # Create table if needed
    create_edinet_master_table(cursor)
    conn.commit()

    # Read CSV file
    print()
    print("📁 READING CSV FILE")
    print("-" * 40)

    try:
        # Read CSV with cp932 encoding, skip the first metadata row
        df = pd.read_csv(
            CSV_FILE_PATH,
            encoding='cp932',
            encoding_errors='replace',
            skiprows=1,
            dtype=str  # Read all as string first to handle various formats
        )

        print(f"✓ Successfully read CSV file")
        print(f"  Total records: {len(df):,}")

        # Extract download date from the first row (if available)
        download_date = '2025-10-21'  # From filename

    except Exception as e:
        print(f"✗ Failed to read CSV: {e}")
        cursor.close()
        conn.close()
        return

    # Clean column names
    df.columns = [
        'edinet_code',           # ＥＤＩＮＥＴコード
        'submitter_type',        # 提出者種別
        'listing_status',        # 上場区分
        'consolidation_flag',    # 連結の有無
        'capital_amount',        # 資本金
        'fiscal_year_end',       # 決算日
        'company_name_jp',       # 提出者名
        'company_name_en',       # 提出者名（英字）
        'company_name_kana',     # 提出者名（ヨミ）
        'address',               # 所在地
        'industry_type',         # 提出者業種
        'securities_code',       # 証券コード
        'corporate_number'       # 提出者法人番号
    ]

    # Data cleaning
    print()
    print("🧹 CLEANING DATA")
    print("-" * 40)

    # Clean each field
    df['edinet_code'] = df['edinet_code'].apply(clean_text_field)
    df['submitter_type'] = df['submitter_type'].apply(clean_text_field)
    df['listing_status'] = df['listing_status'].apply(clean_text_field)
    df['consolidation_flag'] = df['consolidation_flag'].apply(clean_text_field)
    df['capital_amount'] = df['capital_amount'].apply(clean_capital_amount)
    df['fiscal_year_end'] = df['fiscal_year_end'].apply(clean_text_field)
    df['company_name_jp'] = df['company_name_jp'].apply(clean_text_field)
    df['company_name_en'] = df['company_name_en'].apply(clean_text_field)
    df['company_name_kana'] = df['company_name_kana'].apply(clean_text_field)
    df['address'] = df['address'].apply(clean_text_field)
    df['industry_type'] = df['industry_type'].apply(clean_text_field)
    df['securities_code'] = df['securities_code'].apply(clean_securities_code)
    df['corporate_number'] = df['corporate_number'].apply(clean_corporate_number)

    # Add download date
    df['download_date'] = download_date

    print(f"✓ Data cleaned")

    # Show sample data
    print()
    print("📊 SAMPLE DATA")
    print("-" * 40)
    sample = df[df['listing_status'] == '上場'].head(3)
    for _, row in sample.iterrows():
        print(f"  {row['edinet_code']}: {row['company_name_jp']} ({row['securities_code']})")

    # Check for existing data
    print()
    print("🔄 CHECKING EXISTING DATA")
    print("-" * 40)

    cursor.execute("SELECT COUNT(*) FROM edinet_master;")
    existing_count = cursor.fetchone()[0]

    if existing_count > 0:
        print(f"⚠ Found {existing_count:,} existing records")
        print("  Clearing old data...")
        cursor.execute("TRUNCATE TABLE edinet_master CASCADE;")
        print("  ✓ Old data cleared")

    # Prepare data for insertion
    print()
    print("💾 IMPORTING DATA")
    print("-" * 40)

    records = []
    for _, row in df.iterrows():
        record = (
            row['edinet_code'],
            row['submitter_type'],
            row['listing_status'],
            row['consolidation_flag'],
            row['capital_amount'],
            row['fiscal_year_end'],
            row['company_name_jp'],
            row['company_name_en'],
            row['company_name_kana'],
            row['address'],
            row['industry_type'],
            row['securities_code'],
            row['corporate_number'],
            row['download_date']
        )
        records.append(record)

    # Insert data with better error handling
    try:
        insert_query = """
            INSERT INTO edinet_master (
                edinet_code, submitter_type, listing_status, consolidation_flag,
                capital_amount, fiscal_year_end, company_name_jp, company_name_en,
                company_name_kana, address, industry_type, securities_code,
                corporate_number, download_date
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (edinet_code)
            DO UPDATE SET
                submitter_type = EXCLUDED.submitter_type,
                listing_status = EXCLUDED.listing_status,
                consolidation_flag = EXCLUDED.consolidation_flag,
                capital_amount = EXCLUDED.capital_amount,
                fiscal_year_end = EXCLUDED.fiscal_year_end,
                company_name_jp = EXCLUDED.company_name_jp,
                company_name_en = EXCLUDED.company_name_en,
                company_name_kana = EXCLUDED.company_name_kana,
                address = EXCLUDED.address,
                industry_type = EXCLUDED.industry_type,
                securities_code = EXCLUDED.securities_code,
                corporate_number = EXCLUDED.corporate_number,
                download_date = EXCLUDED.download_date,
                updated_at = CURRENT_TIMESTAMP;
        """

        # Insert in smaller batches with progress tracking
        batch_size = 500
        total_imported = 0
        failed_records = []

        for i in range(0, len(records), batch_size):
            batch = records[i:i+batch_size]
            try:
                execute_batch(cursor, insert_query, batch, page_size=100)
                conn.commit()
                total_imported += len(batch)
                print(f"  Progress: {total_imported}/{len(records)} records imported...", end='\r')
            except Exception as batch_error:
                print(f"\n  ⚠ Batch {i//batch_size + 1} failed: {batch_error}")
                # Try inserting one by one to find problematic record
                for j, record in enumerate(batch):
                    try:
                        cursor.execute(insert_query, record)
                        conn.commit()
                        total_imported += 1
                    except Exception as record_error:
                        failed_records.append((i+j, record[0], str(record_error)[:50]))
                        conn.rollback()

        print(f"\n✓ Imported {total_imported:,} records successfully")

        if failed_records:
            print(f"⚠ Failed to import {len(failed_records)} records:")
            for idx, edinet_code, error in failed_records[:5]:  # Show first 5 failures
                print(f"  Row {idx}, EDINET {edinet_code}: {error}")

    except Exception as e:
        print(f"✗ Critical error during import: {e}")
        conn.rollback()
        cursor.close()
        conn.close()
        return

    # Update existing companies table if it exists
    print()
    print("🔄 UPDATING COMPANIES TABLE")
    print("-" * 40)

    try:
        # Check if companies table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'companies'
            );
        """)

        if cursor.fetchone()[0]:
            # Update companies table with master data
            cursor.execute("""
                UPDATE companies c
                SET
                    company_name = COALESCE(m.company_name_jp, c.company_name),
                    company_name_en = COALESCE(m.company_name_en, c.company_name_en),
                    securities_code = COALESCE(m.securities_code, c.securities_code),
                    industry = m.industry_type,
                    listing_market = m.listing_status,
                    updated_at = CURRENT_TIMESTAMP
                FROM edinet_master m
                WHERE c.edinet_code = m.edinet_code;
            """)

            updated_count = cursor.rowcount
            conn.commit()
            print(f"✓ Updated {updated_count} existing company records")

            # Insert new companies from master that don't exist yet
            cursor.execute("""
                INSERT INTO companies (
                    edinet_code, company_name, company_name_en,
                    securities_code, industry, listing_market
                )
                SELECT
                    m.edinet_code, m.company_name_jp, m.company_name_en,
                    m.securities_code, m.industry_type, m.listing_status
                FROM edinet_master m
                LEFT JOIN companies c ON m.edinet_code = c.edinet_code
                WHERE c.edinet_code IS NULL
                AND m.edinet_code IS NOT NULL;
            """)

            inserted_count = cursor.rowcount
            conn.commit()
            print(f"✓ Added {inserted_count} new company records")

    except Exception as e:
        print(f"⚠ Could not update companies table: {e}")
        conn.rollback()

    # Summary statistics
    print()
    print("📈 IMPORT SUMMARY")
    print("-" * 40)

    cursor.execute("""
        SELECT
            COUNT(*) as total_companies,
            COUNT(CASE WHEN listing_status = '上場' THEN 1 END) as listed_companies,
            COUNT(CASE WHEN listing_status = '非上場' THEN 1 END) as unlisted_companies,
            COUNT(DISTINCT industry_type) as unique_industries,
            COUNT(securities_code) as companies_with_code
        FROM edinet_master;
    """)

    stats = cursor.fetchone()
    print(f"Total Companies: {stats[0]:,}")
    print(f"Listed Companies: {stats[1]:,}")
    print(f"Unlisted Companies: {stats[2]:,}")
    print(f"Unique Industries: {stats[3]:,}")
    print(f"Companies with Securities Code: {stats[4]:,}")

    # Show industry distribution
    print()
    print("📊 TOP INDUSTRIES")
    print("-" * 40)

    cursor.execute("""
        SELECT industry_type, COUNT(*) as company_count
        FROM edinet_master
        WHERE industry_type IS NOT NULL
        GROUP BY industry_type
        ORDER BY company_count DESC
        LIMIT 10;
    """)

    industries = cursor.fetchall()
    for industry, count in industries:
        print(f"  {industry}: {count:,} companies")

    # Close connection
    cursor.close()
    conn.close()

    print()
    print("✅ EDINET master data import completed successfully!")
    print("=" * 80)

if __name__ == "__main__":
    import_edinet_master()