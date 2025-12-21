#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import io
import pandas as pd
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

# Find the largest CSV in E00012
company_dir = UNZIP_DIR / "E00012"
if company_dir.exists():
    csv_files = list(company_dir.glob("jpcrp*.csv"))
    if csv_files:
        largest = max(csv_files, key=lambda f: f.stat().st_size)

        print(f"CSV File: {largest.name}")
        print(f"Size: {largest.stat().st_size:,} bytes")
        print("\nTrying encodings...")

        for encoding in ['utf-16', 'utf-16-le', 'utf-8', 'shift-jis']:
            try:
                df = pd.read_csv(largest, encoding=encoding, sep='\t', nrows=5)
                if len(df.columns) > 1:
                    print(f"\n✓ SUCCESS with encoding: {encoding}")
                    print(f"\nColumns ({len(df.columns)} total):")
                    for i, col in enumerate(df.columns, 1):
                        print(f"  {i:2}. {col}")

                    print(f"\nFirst 3 rows:")
                    print(df.head(3).to_string())
                    break
            except Exception as e:
                print(f"  ✗ {encoding}: {e}")
