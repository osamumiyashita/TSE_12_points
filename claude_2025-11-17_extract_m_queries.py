"""
Extract Power Query M formulas from Excel files
Created: 2025-11-17
Purpose: Extract M queries from both versions of ROIC_Current_1+2_ranking_ver.2.xlsm to analyze テーブル8 issue
"""

import zipfile
import xml.etree.ElementTree as ET
import os
from pathlib import Path

def extract_m_queries(xlsm_path):
    """Extract all M queries from an Excel file"""
    queries = {}

    try:
        with zipfile.ZipFile(xlsm_path, 'r') as zip_ref:
            # Power Query queries are stored in customXml folder
            namelist = zip_ref.namelist()

            # Look for query files
            query_files = [f for f in namelist if 'customXml' in f or 'queryTable' in f]

            print(f"\nFound {len(query_files)} potential query files in {Path(xlsm_path).name}")

            # Try to extract from xl/queryTables/ if exists
            querytable_files = [f for f in namelist if f.startswith('xl/queryTables/')]
            for qfile in querytable_files:
                content = zip_ref.read(qfile).decode('utf-8', errors='ignore')
                print(f"  - {qfile}")
                if 'テーブル8' in content or 'Table8' in content:
                    print(f"    *** Found テーブル8 reference! ***")

            # Try to extract from xl/connections.xml
            if 'xl/connections.xml' in namelist:
                conn_content = zip_ref.read('xl/connections.xml').decode('utf-8', errors='ignore')
                queries['connections.xml'] = conn_content
                print("  - xl/connections.xml extracted")

            # Try to extract from customXml
            customxml_files = [f for f in namelist if f.startswith('customXml/')]
            for cfile in customxml_files:
                content = zip_ref.read(cfile).decode('utf-8', errors='ignore')
                queries[cfile] = content
                if 'テーブル8' in content or 'Table8' in content:
                    print(f"  - {cfile} *** Contains テーブル8! ***")

    except Exception as e:
        print(f"Error extracting queries: {e}")

    return queries

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    file1 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    file2 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2.xlsm")

    print("=" * 80)
    print("EXTRACTING M QUERIES FROM EXCEL FILES")
    print("=" * 80)

    print("\n[1] UPDATED FILE (テーブル8 is empty):")
    queries1 = extract_m_queries(file1)

    print("\n[2] ORIGINAL FILE (before update):")
    queries2 = extract_m_queries(file2)

    # Save extracted queries
    output_dir = os.path.join(base_path, "m_query_analysis")
    os.makedirs(output_dir, exist_ok=True)

    # Save queries from file 1
    for filename, content in queries1.items():
        safe_name = filename.replace('/', '_').replace('\\', '_')
        output_path = os.path.join(output_dir, f"updated_{safe_name}")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    # Save queries from file 2
    for filename, content in queries2.items():
        safe_name = filename.replace('/', '_').replace('\\', '_')
        output_path = os.path.join(output_dir, f"original_{safe_name}")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    print(f"\n{'=' * 80}")
    print(f"Queries extracted to: {output_dir}")
    print(f"  - Updated file: {len(queries1)} files")
    print(f"  - Original file: {len(queries2)} files")
    print(f"{'=' * 80}")

if __name__ == "__main__":
    main()
