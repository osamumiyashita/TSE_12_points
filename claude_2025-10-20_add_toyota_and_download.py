#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Add Toyota to EDINET database and download 10 years of data
"""

import psycopg2
import subprocess
import sys

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def add_toyota_to_database():
    """Add Toyota's EDINET code to the database"""
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        # Check if Toyota already exists
        cur.execute("""
            SELECT edinet_code FROM companies
            WHERE securities_code = '7203' OR edinet_code = 'E02144'
        """)
        existing = cur.fetchone()

        if existing:
            print(f"[OK] Toyota already in database with EDINET code: {existing[0]}")
        else:
            # Insert Toyota
            cur.execute("""
                INSERT INTO companies (edinet_code, securities_code, company_name, company_name_en)
                VALUES ('E02144', '7203', 'トヨタ自動車株式会社', 'TOYOTA MOTOR CORPORATION')
                ON CONFLICT (edinet_code) DO UPDATE
                SET securities_code = EXCLUDED.securities_code,
                    company_name = EXCLUDED.company_name,
                    company_name_en = EXCLUDED.company_name_en
            """)
            conn.commit()
            print("[OK] Added Toyota (7203) with EDINET code E02144 to database")

        # Verify the addition
        cur.execute("""
            SELECT securities_code, edinet_code, company_name
            FROM companies
            WHERE securities_code IS NOT NULL
            ORDER BY securities_code
        """)

        print("\nCurrent companies in database:")
        for row in cur.fetchall():
            print(f"  {row[0]}: {row[1]} - {row[2]}")

        cur.close()
        conn.close()
        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

def download_toyota_data():
    """Run the EDINET downloader for Toyota"""
    print("\n" + "="*60)
    print("Starting Toyota EDINET data download (10 years)")
    print("="*60 + "\n")

    # Run the downloader
    cmd = [
        sys.executable,
        "claude_2025-10-20_edinet_api_smart_downloader.py",
        "--codes", "7203",
        "--years", "10"
    ]

    result = subprocess.run(cmd, capture_output=False, text=True)
    return result.returncode == 0

if __name__ == "__main__":
    print("Toyota EDINET Data Setup")
    print("="*60)

    # Step 1: Add Toyota to database
    if add_toyota_to_database():
        # Step 2: Download data
        if download_toyota_data():
            print("\n[SUCCESS] Successfully completed Toyota data setup and download!")
        else:
            print("\n[WARNING] Download process encountered issues")
    else:
        print("\n[ERROR] Failed to add Toyota to database")