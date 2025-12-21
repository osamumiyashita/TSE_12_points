#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check EXACTLY which folders have been imported vs not imported"""
import os
import sys
import io
import psycopg2
from pathlib import Path
from dotenv import load_dotenv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
load_dotenv()

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD')
}

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

print("=" * 80)
print("Checking Import Status: Folders vs Database")
print("=" * 80)
print()

# Step 1: Get all EDINET codes from unzipped folders
print("Step 1: Scanning unzipped folders...")
folders = [f for f in UNZIP_DIR.iterdir() if f.is_dir()]
print(f"Total folders: {len(folders)}")

# Extract EDINET codes from folder names
folder_edinet_codes = {}
for folder in folders:
    # Folder format: 1301_E00012_yuho_2025-06
    parts = folder.name.split('_')
    if len(parts) >= 2 and parts[1].startswith('E'):
        edinet_code = parts[1]
        if edinet_code not in folder_edinet_codes:
            folder_edinet_codes[edinet_code] = []
        folder_edinet_codes[edinet_code].append(folder.name)

print(f"Unique EDINET codes in folders: {len(folder_edinet_codes)}")
print()

# Step 2: Check database status for these EDINET codes
print("Step 2: Checking database status...")
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# Get all companies with their download status
cursor.execute("""
    SELECT edinet_code, securities_code, company_name, last_download_date
    FROM edinet.target_companies
    WHERE edinet_code IN (%s)
    ORDER BY edinet_code
""" % ','.join([f"'{code}'" for code in folder_edinet_codes.keys()]))

db_status = {}
for row in cursor.fetchall():
    edinet_code, sec_code, company_name, download_date = row
    db_status[edinet_code] = {
        'sec_code': sec_code,
        'company_name': company_name,
        'download_date': download_date
    }

print(f"Companies found in database: {len(db_status)}")
print()

# Step 3: Compare
imported = []
not_imported = []
not_in_db = []

for edinet_code, folders_list in folder_edinet_codes.items():
    if edinet_code not in db_status:
        not_in_db.append((edinet_code, folders_list))
    elif db_status[edinet_code]['download_date'] is not None:
        imported.append((edinet_code, db_status[edinet_code], folders_list))
    else:
        not_imported.append((edinet_code, db_status[edinet_code], folders_list))

print("=" * 80)
print("RESULTS:")
print("=" * 80)
print(f"Total folders with data: {len(folders)}")
print(f"Unique EDINET codes: {len(folder_edinet_codes)}")
print()
print(f"✓ Already imported (have download_date): {len(imported)}")
print(f"✗ NOT imported (NULL download_date): {len(not_imported)}")
print(f"⚠ Not in database: {len(not_in_db)}")
print()

# Show NOT imported companies
print("=" * 80)
print(f"NOT IMPORTED Companies ({len(not_imported)} companies):")
print("=" * 80)
for edinet_code, info, folders_list in sorted(not_imported)[:50]:
    print(f"{edinet_code} - {info['sec_code']} - {info['company_name']}")
    for folder_name in folders_list:
        print(f"  Folder: {folder_name}")

if len(not_imported) > 50:
    print(f"\n... and {len(not_imported) - 50} more companies")

print()

# Show already imported
print("=" * 80)
print(f"Already IMPORTED Companies ({len(imported)} companies):")
print("=" * 80)
for edinet_code, info, folders_list in sorted(imported)[:20]:
    print(f"{edinet_code} - {info['sec_code']} - {info['company_name']} - Downloaded: {info['download_date']}")

if len(imported) > 20:
    print(f"\n... and {len(imported) - 20} more companies")

cursor.close()
conn.close()

print()
print("=" * 80)
print("SUMMARY:")
print("=" * 80)
print(f"Total folders ready to import: {len(folders)}")
print(f"Already processed: {len(imported)}")
print(f"NEED TO PROCESS NOW: {len(not_imported)}")
print("=" * 80)
