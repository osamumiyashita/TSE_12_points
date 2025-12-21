"""
Compare ALL queries between working and broken versions
Created: 2025-11-17
Focus on: 改善期間 and 経過措置 tables
"""

import zipfile
import xml.etree.ElementTree as ET
import os

def extract_all_queries(xlsm_path):
    """Extract all Power Query formulas"""

    queries = {}

    try:
        with zipfile.ZipFile(xlsm_path, 'r') as zip_ref:
            if 'xl/connections.xml' in zip_ref.namelist():
                connections_xml = zip_ref.read('xl/connections.xml').decode('utf-8', errors='ignore')
                root = ET.fromstring(connections_xml)
                ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

                for connection in root.findall('.//main:connection', ns):
                    name = connection.get('name', 'Unknown')
                    dbpr = connection.find('.//main:dbPr', ns)
                    if dbpr is not None:
                        command = dbpr.get('command', '')
                        if command:
                            queries[name] = command
    except Exception as e:
        print(f"Error: {e}")

    return queries

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    file1 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    file2 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2.xlsm")

    print("="*100)
    print("EXTRACTING ALL QUERIES")
    print("="*100)

    q1 = extract_all_queries(file1)
    q2 = extract_all_queries(file2)

    print(f"\nUpdated file: {len(q1)} queries")
    print(f"Original file: {len(q2)} queries")

    # Find differences
    print("\n" + "="*100)
    print("COMPARING ALL QUERIES")
    print("="*100)

    all_names = set(list(q1.keys()) + list(q2.keys()))

    differences = []
    kaizen_related = []

    for name in sorted(all_names):
        # Check if related to 改善期間 or 経過措置
        is_kaizen = any(x in name for x in ['改善期間', '経過措置', 'テーブル8'])

        if name in q1 and name in q2:
            if q1[name] != q2[name]:
                differences.append(name)
                if is_kaizen:
                    kaizen_related.append(name)
                    print(f"\n*** DIFFERENCE FOUND: {name} ***")
                    print(f"\n[UPDATED]:\n{q1[name][:300]}...")
                    print(f"\n[ORIGINAL]:\n{q2[name][:300]}...")
        elif name in q1:
            print(f"\nNEW in updated: {name}")
        elif name in q2:
            print(f"\nREMOVED from updated: {name}")

    # Summary
    print("\n" + "="*100)
    print("SUMMARY")
    print("="*100)
    print(f"Total queries with differences: {len(differences)}")
    print(f"Kaizen-related differences: {len(kaizen_related)}")

    if len(differences) == 0:
        print("\n==> ALL QUERIES ARE IDENTICAL!")
        print("==> The problem is likely in the SOURCE DATA, not the M queries")
        print("==> Need to check worksheet tables/ranges that feed テーブル8")
    else:
        print("\nQueries with differences:")
        for name in differences:
            print(f"  - {name}")

    # Save all queries for inspection
    output_dir = os.path.join(base_path, "m_query_analysis")
    os.makedirs(output_dir, exist_ok=True)

    # Save comparison report
    with open(os.path.join(output_dir, "query_comparison_report.txt"), 'w', encoding='utf-8') as f:
        f.write("QUERY COMPARISON REPORT\n")
        f.write("="*100 + "\n\n")
        f.write(f"Updated file: {len(q1)} queries\n")
        f.write(f"Original file: {len(q2)} queries\n")
        f.write(f"Differences found: {len(differences)}\n\n")

        if differences:
            f.write("\nQUERIES WITH DIFFERENCES:\n")
            f.write("-"*100 + "\n")
            for name in differences:
                f.write(f"\n{name}\n")
                f.write(f"  Updated: {q1.get(name, 'N/A')[:100]}...\n")
                f.write(f"  Original: {q2.get(name, 'N/A')[:100]}...\n")

    print(f"\nReport saved to: {output_dir}/query_comparison_report.txt")

if __name__ == "__main__":
    main()
