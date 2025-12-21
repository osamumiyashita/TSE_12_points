#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test folder search logic"""
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

# Test search for E00012
test_code = "E00012"
print(f"Searching for EDINET code: {test_code}")
print(f"Unzip directory: {UNZIP_DIR}")
print(f"Directory exists: {UNZIP_DIR.exists()}")
print()

print("Method 1: Direct iteration")
company_folder = None
for folder in UNZIP_DIR.iterdir():
    if folder.is_dir():
        print(f"  Checking folder: {folder.name} - Contains '{test_code}': {test_code in folder.name}")
        if test_code in folder.name:
            company_folder = folder
            break

if company_folder:
    print(f"\n✓ Found: {company_folder}")
    print(f"  XBRL_TO_CSV exists: {(company_folder / 'XBRL_TO_CSV').exists()}")
    if (company_folder / 'XBRL_TO_CSV').exists():
        csv_files = list((company_folder / 'XBRL_TO_CSV').glob('jpcrp*.csv'))
        print(f"  CSV files found: {len(csv_files)}")
        for csv in csv_files:
            print(f"    - {csv.name}")
else:
    print(f"\n✗ Not found")
