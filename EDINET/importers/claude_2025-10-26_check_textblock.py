#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check TextBlock Data
テキストブロックデータの確認

Check if we have TextBlock data in the CSV and database
"""

import psycopg2
import pandas as pd
import sys
import io
from pathlib import Path

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Directories
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

def check_textblock():
    """Check for TextBlock data"""

    print("=" * 80)
    print("TextBlock Data Check")
    print("テキストブロックデータの確認")
    print("=" * 80)

    # Step 1: Check CSV file for TextBlock entries
    print("\n📄 Checking CSV file for TextBlock data...")
    print("-" * 60)

    # Use the already extracted file
    csv_path = UNZIP_DIR / "1301_E00012_yuho_2025-06" / "jpcrp030000-asr-001_E00012-000_2025-03-31_01_2025-06-25.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path, encoding='utf-16', sep='\t', low_memory=False)

        # Find TextBlock entries
        textblock_mask = df['要素ID'].str.contains('TextBlock', na=False)
        textblock_entries = df[textblock_mask]

        print(f"Total rows in CSV: {len(df)}")
        print(f"TextBlock entries: {len(textblock_entries)}")

        if len(textblock_entries) > 0:
            print("\nSample TextBlock entries:")
            print("-" * 40)

            # Show first 10 TextBlock entries
            for idx, row in textblock_entries.head(10).iterrows():
                element_id = row['要素ID']
                element_name = row['項目名']
                value = str(row['値'])[:100] if pd.notna(row['値']) else "NULL"

                print(f"\n📝 {element_id}")
                print(f"   Name: {element_name}")
                print(f"   Value: {value}...")

            # Group by type
            print("\n📊 TextBlock Categories:")
            print("-" * 40)
            categories = textblock_entries['項目名'].value_counts().head(20)
            for name, count in categories.items():
                print(f"  {name}: {count} entries")
    else:
        print(f"CSV file not found: {csv_path}")

    # Step 2: Check database for TextBlock data
    print("\n💾 Checking database for TextBlock data...")
    print("-" * 60)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Check for TextBlock in imported data
        cursor.execute("""
            SELECT COUNT(*)
            FROM financial_reports
            WHERE element_id LIKE '%TextBlock%'
        """)
        db_textblock_count = cursor.fetchone()[0]

        print(f"TextBlock entries in database: {db_textblock_count}")

        if db_textblock_count > 0:
            # Get sample TextBlock data
            cursor.execute("""
                SELECT element_id, element_name_jp,
                       LENGTH(value) as value_length,
                       LEFT(value, 100) as value_preview
                FROM financial_reports
                WHERE element_id LIKE '%TextBlock%'
                AND edinet_code = 'E00012'
                LIMIT 10
            """)

            samples = cursor.fetchall()
            print("\nSample TextBlock entries in database:")
            print("-" * 40)
            for row in samples:
                print(f"\n📝 {row[0]}")
                print(f"   Name: {row[1]}")
                print(f"   Value Length: {row[2]} characters")
                print(f"   Preview: {row[3]}...")

        # Check what types of data we have
        cursor.execute("""
            SELECT
                CASE
                    WHEN element_id LIKE '%TextBlock%' THEN 'TextBlock'
                    WHEN value ~ '^[0-9\-\.]+$' THEN 'Numeric'
                    WHEN LENGTH(value) > 100 THEN 'Long Text'
                    ELSE 'Short Text'
                END as data_type,
                COUNT(*) as count
            FROM financial_reports
            WHERE edinet_code = 'E00012'
            GROUP BY data_type
            ORDER BY count DESC
        """)

        data_types = cursor.fetchall()
        print("\n📊 Data Types in Database for E00012:")
        print("-" * 40)
        for dtype, count in data_types:
            print(f"  {dtype}: {count} entries")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Database error: {e}")

    print("\n" + "=" * 80)
    print("Analysis Complete")
    print("=" * 80)

if __name__ == "__main__":
    check_textblock()