"""
Find all Power Query definitions including テーブル8
Created: 2025-11-17
"""

import re
import os

def find_queries_in_file(filepath, search_term=""):
    """Find Power Query definitions in a file"""

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # Search for the term
        if search_term and search_term in content:
            print(f"\n✓ Found '{search_term}' in {os.path.basename(filepath)}")

            # Try to extract surrounding context
            idx = content.find(search_term)
            start = max(0, idx - 500)
            end = min(len(content), idx + 500)
            context = content[start:end]

            print(f"Context preview:\n{context}\n")

            # Look for query formulas
            formula_patterns = [
                r'<Formula>(.*?)</Formula>',
                r'<formula>(.*?)</formula>',
                r'let\s+.*?in\s+\S+',
            ]

            for pattern in formula_patterns:
                matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)
                if matches:
                    print(f"Found {len(matches)} formula matches with pattern: {pattern[:30]}...")

        return search_term in content

    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return False

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\m_query_analysis"

    search_terms = ['テーブル8', 'Table8', 'table8', 'Table 8', '�e�[�u��8']

    print("=" * 100)
    print("SEARCHING FOR テーブル8 IN ALL EXTRACTED FILES")
    print("=" * 100)

    files = [f for f in os.listdir(base_path) if f.endswith('.xml')]

    found_in = []

    for filename in files:
        filepath = os.path.join(base_path, filename)

        for term in search_terms:
            if find_queries_in_file(filepath, term):
                found_in.append((filename, term))
                break

    print("\n" + "=" * 100)
    print("SUMMARY")
    print("=" * 100)
    print(f"Files searched: {len(files)}")
    print(f"Files containing テーブル8: {len(set([f[0] for f in found_in]))}")

    if found_in:
        print("\nテーブル8 found in:")
        for fname, term in found_in:
            print(f"  - {fname} (searched: '{term}')")
    else:
        print("\n⚠️  テーブル8 not found in any extracted XML files")
        print("     This suggests the query might be embedded in a different format")
        print("     Let's search for all table/query names instead...")

        # Search for query/table patterns
        print("\n" + "=" * 100)
        print("SEARCHING FOR ALL QUERY/TABLE DEFINITIONS")
        print("=" * 100)

        for filename in files[:3]:  # Check first 3 files
            filepath = os.path.join(base_path, filename)
            print(f"\n{filename}:")
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # Look for table/query names
            patterns = [
                r'Name="([^"]*)"',
                r'name="([^"]*)"',
                r'<Name>([^<]*)</Name>',
            ]

            all_names = set()
            for pattern in patterns:
                names = re.findall(pattern, content)
                all_names.update(names)

            # Filter for relevant names
            relevant = [n for n in all_names if any(x in n.lower() for x in ['table', 'query', 'テーブル', '改善', '経過'])]
            if relevant:
                print(f"  Found {len(relevant)} relevant names:")
                for name in sorted(relevant)[:20]:  # Show first 20
                    print(f"    - {name}")

if __name__ == "__main__":
    main()
