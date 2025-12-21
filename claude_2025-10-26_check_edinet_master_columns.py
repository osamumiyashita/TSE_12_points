#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check column names in public.edinet_master table
Created: 2025-10-26
"""

import os
import sys
import io
import psycopg2
from dotenv import load_dotenv

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Load environment
load_dotenv()

# Database config
DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

def main():
    """Check edinet_master table structure"""
    print("=" * 80)
    print("Check public.edinet_master Table Structure")
    print("=" * 80)
    print()

    # Connect to database
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("✓ Connected")
    print()

    # Get column names
    print("Querying column names...")
    cursor.execute("""
        SELECT column_name, data_type, character_maximum_length
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = 'edinet_master'
        ORDER BY ordinal_position;
    """)

    columns = cursor.fetchall()

    print(f"Found {len(columns)} columns:")
    print()
    print(f"{'Column Name':<30} {'Type':<20} {'Max Length':<15}")
    print("-" * 80)

    for col_name, data_type, max_length in columns:
        length_str = str(max_length) if max_length else "N/A"
        print(f"{col_name:<30} {data_type:<20} {length_str:<15}")

    print()

    # Sample some data to see the values
    print("Sample data (first 5 rows):")
    print()
    cursor.execute("SELECT * FROM public.edinet_master LIMIT 5;")

    # Get column names from cursor
    col_names = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()

    # Print column headers
    header = " | ".join([f"{name[:15]:<15}" for name in col_names[:10]])  # Show first 10 columns
    print(header)
    print("-" * len(header))

    # Print rows
    for row in rows:
        row_str = " | ".join([f"{str(val)[:15]:<15}" for val in row[:10]])  # Show first 10 columns
        print(row_str)

    # Close connection
    cursor.close()
    conn.close()

    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
