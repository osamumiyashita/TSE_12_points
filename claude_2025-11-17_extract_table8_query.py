"""
Extract テーブル8 (Table8) M query from connections.xml
Created: 2025-11-17
"""

import xml.etree.ElementTree as ET
import re
import html

def extract_table8_query(xml_file):
    """Extract テーブル8 query from connections.xml"""

    with open(xml_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find all connection definitions
    # Look for テーブル8 or Table8
    pattern = r'<connection[^>]*>.*?</connection>'
    connections = re.findall(pattern, content, re.DOTALL)

    table8_query = None
    table8_connection = None

    for conn in connections:
        if 'テーブル8' in conn or 'Table8' in conn or 'table8' in conn.lower():
            table8_connection = conn
            # Extract the M formula
            formula_match = re.search(r'<formula>(.*?)</formula>', conn, re.DOTALL)
            if formula_match:
                table8_query = html.unescape(formula_match.group(1))
            break

    return table8_query, table8_connection

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\m_query_analysis"

    print("=" * 100)
    print("EXTRACTING テーブル8 M QUERY")
    print("=" * 100)

    # Original file (before update - working)
    print("\n[ORIGINAL FILE - テーブル8 working]")
    print("-" * 100)
    original_query, original_conn = extract_table8_query(f"{base_path}/original_connections.xml")
    if original_query:
        print(f"Query length: {len(original_query)} characters")
        print("\nM QUERY:")
        print(original_query)
    else:
        print("テーブル8 not found in original file")

    # Updated file (after update - empty)
    print("\n\n[UPDATED FILE - テーブル8 empty]")
    print("-" * 100)
    updated_query, updated_conn = extract_table8_query(f"{base_path}/updated_connections.xml")
    if updated_query:
        print(f"Query length: {len(updated_query)} characters")
        print("\nM QUERY:")
        print(updated_query)
    else:
        print("テーブル8 not found in updated file")

    # Save to files for comparison
    if original_query:
        with open(f"{base_path}/original_table8_query.txt", 'w', encoding='utf-8') as f:
            f.write(original_query)
        print(f"\n✓ Original query saved to: {base_path}/original_table8_query.txt")

    if updated_query:
        with open(f"{base_path}/updated_table8_query.txt", 'w', encoding='utf-8') as f:
            f.write(updated_query)
        print(f"✓ Updated query saved to: {base_path}/updated_table8_query.txt")

    # Compare queries
    print("\n" + "=" * 100)
    print("COMPARISON")
    print("=" * 100)

    if original_query and updated_query:
        if original_query == updated_query:
            print("⚠️  QUERIES ARE IDENTICAL - Issue is likely in dependency tables (改善期間/経過措置)")
        else:
            print("❌ QUERIES ARE DIFFERENT - This is the root cause!")
            print(f"\nOriginal length: {len(original_query)} chars")
            print(f"Updated length:  {len(updated_query)} chars")
            print(f"Difference:      {len(updated_query) - len(original_query)} chars")

if __name__ == "__main__":
    main()
