"""
Extract Power Query connection formulas from Excel workbook
Created: 2025-11-17
Purpose: Extract and compare M formulas between working and broken versions
"""

import zipfile
import xml.etree.ElementTree as ET
import os
import re

def extract_queries_from_xlsm(xlsm_path):
    """Extract all Power Query formulas from Excel file"""

    queries = {}

    try:
        with zipfile.ZipFile(xlsm_path, 'r') as zip_ref:
            # Read connections.xml which contains Power Query formulas
            if 'xl/connections.xml' in zip_ref.namelist():
                connections_xml = zip_ref.read('xl/connections.xml').decode('utf-8', errors='ignore')

                # Parse XML
                root = ET.fromstring(connections_xml)

                # Find all connections
                ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

                for connection in root.findall('.//main:connection', ns):
                    name = connection.get('name', 'Unknown')

                    # Look for dbPr (database properties) which contains the formula
                    dbpr = connection.find('.//main:dbPr', ns)
                    if dbpr is not None:
                        command = dbpr.get('command', '')
                        if command:
                            queries[name] = command

    except Exception as e:
        print(f"Error extracting from {os.path.basename(xlsm_path)}: {e}")

    return queries

def compare_queries(queries1, queries2, name1, name2):
    """Compare two sets of queries"""

    print("\n" + "="*100)
    print(f"COMPARING QUERIES: {name1} vs {name2}")
    print("="*100)

    all_names = set(list(queries1.keys()) + list(queries2.keys()))

    table8_queries = {}

    for qname in sorted(all_names):
        if 'table8' in qname.lower() or 'テーブル8' in qname:
            print(f"\n*** FOUND TABLE8 QUERY: {qname} ***")

            if qname in queries1:
                print(f"\n[{name1}] Query:")
                print(queries1[qname][:500] + "..." if len(queries1[qname]) > 500 else queries1[qname])
                table8_queries[name1] = queries1[qname]

            if qname in queries2:
                print(f"\n[{name2}] Query:")
                print(queries2[qname][:500] + "..." if len(queries2[qname]) > 500 else queries2[qname])
                table8_queries[name2] = queries2[qname]

            if qname in queries1 and qname in queries2:
                if queries1[qname] == queries2[qname]:
                    print("\n==> QUERIES ARE IDENTICAL")
                else:
                    print("\n==> QUERIES ARE DIFFERENT!")

    return table8_queries

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    file1 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    file2 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2.xlsm")

    print("="*100)
    print("EXTRACTING POWER QUERY FORMULAS")
    print("="*100)

    print("\n[1] Extracting from UPDATED file (Table8 empty)...")
    queries1 = extract_queries_from_xlsm(file1)
    print(f"    Found {len(queries1)} queries")

    print("\n[2] Extracting from ORIGINAL file (before update)...")
    queries2 = extract_queries_from_xlsm(file2)
    print(f"    Found {len(queries2)} queries")

    # List all query names
    print("\n" + "="*100)
    print("ALL QUERY NAMES")
    print("="*100)

    all_names = set(list(queries1.keys()) + list(queries2.keys()))
    for name in sorted(all_names):
        in1 = "[1]" if name in queries1 else "   "
        in2 = "[2]" if name in queries2 else "   "
        marker = " <-- TABLE8!" if ('table8' in name.lower() or 'テーブル8' in name) else ""
        print(f"{in1} {in2}  {name}{marker}")

    # Compare queries
    table8_queries = compare_queries(queries1, queries2, "UPDATED", "ORIGINAL")

    # Save Table8 queries to files
    output_dir = os.path.join(base_path, "m_query_analysis")
    os.makedirs(output_dir, exist_ok=True)

    for version, query in table8_queries.items():
        filename = f"table8_query_{version.lower()}.txt"
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(query)
        print(f"\nSaved {version} Table8 query to: {filepath}")

if __name__ == "__main__":
    main()
