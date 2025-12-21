#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Single ZIP File Processing
単一ZIPファイルのテスト処理

This script tests processing of a single ZIP file:
1. Unzip to edinet_downloads/unzip
2. Find the largest CSV file
3. Import to database

Created: 2025-10-26
"""

import os
import sys
import io
import zipfile
import pandas as pd
import psycopg2
from pathlib import Path
from datetime import datetime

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
ZIP_DIR = BASE_DIR / "edinet_downloads" / "zip"
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

def test_single_zip():
    """Test processing of a single ZIP file"""

    print("=" * 80)
    print("TEST: Single ZIP File Processing")
    print("=" * 80)

    # Get first ZIP file
    zip_files = list(ZIP_DIR.glob("*.zip"))
    if not zip_files:
        print("No ZIP files found!")
        return

    # Take the first file for testing
    test_zip = zip_files[0]
    print(f"\n📁 Testing with: {test_zip.name}")
    print(f"   Size: {test_zip.stat().st_size / 1024 / 1024:.2f} MB")

    # Step 1: Extract ZIP file
    print("\n" + "="*60)
    print("STEP 1: Extracting ZIP file...")
    print("="*60)

    extract_dir = UNZIP_DIR / test_zip.stem
    extract_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(test_zip, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print(f"✓ Extracted to: {extract_dir}")
    except Exception as e:
        print(f"✗ Failed to extract: {e}")
        return

    # Step 2: Find all CSV files
    print("\n" + "="*60)
    print("STEP 2: Finding CSV files...")
    print("="*60)

    csv_files = list(extract_dir.glob("**/*.csv"))
    print(f"Found {len(csv_files)} CSV file(s):")

    if not csv_files:
        print("No CSV files found!")
        return

    # List all CSV files with sizes
    csv_info = []
    for csv_file in csv_files:
        size = csv_file.stat().st_size
        csv_info.append((csv_file, size))
        print(f"  - {csv_file.name}: {size / 1024:.2f} KB")

    # Step 3: Find the largest CSV file
    print("\n" + "="*60)
    print("STEP 3: Selecting largest CSV file...")
    print("="*60)

    largest_csv = max(csv_info, key=lambda x: x[1])
    largest_file, largest_size = largest_csv

    print(f"📊 Largest file: {largest_file.name}")
    print(f"   Size: {largest_size / 1024:.2f} KB")

    # Step 4: Read and analyze the largest CSV
    print("\n" + "="*60)
    print("STEP 4: Reading and analyzing CSV...")
    print("="*60)

    # Try different encodings
    encodings = ['utf-16', 'utf-16-le', 'utf-8-sig', 'shift-jis', 'cp932', 'utf-8']
    df = None

    for encoding in encodings:
        try:
            # Try tab-separated first
            df = pd.read_csv(largest_file, encoding=encoding, sep='\t', low_memory=False)
            if len(df.columns) > 1:
                print(f"✓ Successfully read with encoding: {encoding} (tab-separated)")
                break

            # Try comma-separated
            df = pd.read_csv(largest_file, encoding=encoding, sep=',', low_memory=False)
            if len(df.columns) > 1:
                print(f"✓ Successfully read with encoding: {encoding} (comma-separated)")
                break
        except:
            continue

    if df is None:
        print("✗ Could not read CSV file")
        return

    print(f"\nDataFrame Info:")
    print(f"  - Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"  - Columns: {list(df.columns[:10])}..." if len(df.columns) > 10 else f"  - Columns: {list(df.columns)}")

    # Show first few rows
    print("\nFirst 5 rows (first 5 columns):")
    print(df.iloc[:5, :5].to_string())

    # Step 5: Check for key columns
    print("\n" + "="*60)
    print("STEP 5: Analyzing data structure...")
    print("="*60)

    # Look for key columns that might contain financial data
    key_patterns = ['element', 'value', '要素', '値', '金額', 'amount', 'edinet', 'code']
    found_columns = []

    for col in df.columns:
        for pattern in key_patterns:
            if pattern.lower() in str(col).lower():
                found_columns.append(col)
                break

    print(f"Found {len(found_columns)} potentially relevant columns:")
    for col in found_columns[:10]:
        # Show column name and sample values
        non_null = df[col].dropna()
        if len(non_null) > 0:
            sample = non_null.iloc[0] if len(non_null) > 0 else "N/A"
            print(f"  - {col}: {str(sample)[:50]}...")

    # Step 6: Test database connection and import
    print("\n" + "="*60)
    print("STEP 6: Testing database import...")
    print("="*60)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Connected to database")

        # Check what columns exist in financial_reports table
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'financial_reports'
                ORDER BY ordinal_position;
            """)
            db_columns = [row[0] for row in cursor.fetchall()]
            print(f"\nDatabase columns in financial_reports:")
            print(f"  {', '.join(db_columns[:10])}...")

        # Try to map CSV columns to database columns
        print("\n📋 Attempting to map CSV to database columns...")

        # Common EDINET CSV column mappings
        column_mapping = {
            'EDINETコード': 'edinet_code',
            'EDINET code': 'edinet_code',
            '証券コード': 'securities_code',
            '要素ID': 'element_id',
            'element_id': 'element_id',
            '要素名': 'element_name_jp',
            '値': 'value',
            'value': 'value',
            '相対年度': 'period_type',
            'コンテキストID': 'context_ref',
            '単位ID': 'unit_ref'
        }

        mapped_columns = {}
        for csv_col in df.columns:
            for key, db_col in column_mapping.items():
                if key in csv_col or csv_col == key:
                    mapped_columns[csv_col] = db_col
                    print(f"  ✓ Mapped: {csv_col} -> {db_col}")

        if len(mapped_columns) > 0:
            print(f"\n✓ Successfully mapped {len(mapped_columns)} columns")
        else:
            print("\n⚠ No columns could be mapped automatically")
            print("CSV columns available:")
            for i, col in enumerate(df.columns[:20], 1):
                print(f"  {i}. {col}")

        conn.close()

    except Exception as e:
        print(f"✗ Database error: {e}")

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    print(f"\nSummary:")
    print(f"  - ZIP file: {test_zip.name}")
    print(f"  - Largest CSV: {largest_file.name} ({largest_size / 1024:.2f} KB)")
    print(f"  - Data rows: {df.shape[0]}")
    print(f"  - Data columns: {df.shape[1]}")
    print(f"  - Mapped columns: {len(mapped_columns)}")

if __name__ == "__main__":
    test_single_zip()