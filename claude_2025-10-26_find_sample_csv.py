#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find sample CSV from unzipped directories"""
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

# Find first directory with CSV
for company_dir in UNZIP_DIR.iterdir():
    if company_dir.is_dir():
        csv_files = list(company_dir.glob("*.csv"))
        if csv_files:
            largest = max(csv_files, key=lambda f: f.stat().st_size)
            print(f"Sample CSV found:")
            print(f"  Company: {company_dir.name}")
            print(f"  File: {largest.name}")
            print(f"  Size: {largest.stat().st_size:,} bytes")
            print(f"  Path: {largest}")

            # Show first few lines
            print(f"\nFirst 5 lines:")
            try:
                with open(largest, 'r', encoding='utf-16') as f:
                    for i, line in enumerate(f):
                        if i >= 5:
                            break
                        print(f"  {line.rstrip()}")
            except:
                try:
                    with open(largest, 'r', encoding='utf-8') as f:
                        for i, line in enumerate(f):
                            if i >= 5:
                                break
                            print(f"  {line.rstrip()}")
                except Exception as e:
                    print(f"  Error reading: {e}")

            break
