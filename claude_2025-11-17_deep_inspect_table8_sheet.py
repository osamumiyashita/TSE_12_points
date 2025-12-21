"""
Deep inspection of テーブル8 worksheet to find why Power Query returns 0 rows
Created: 2025-11-17
"""

import openpyxl
import os

def deep_inspect_table8_sheet(file_path):
    """Inspect the テーブル8 worksheet in detail"""

    print(f"\n{'='*100}")
    print(f"DEEP INSPECTION: {os.path.basename(file_path)}")
    print(f"{'='*100}")

    wb = openpyxl.load_workbook(file_path, data_only=True)

    # Find テーブル8 sheet
    table8_sheet = None
    for sheet_name in wb.sheetnames:
        if 'テーブル8' in sheet_name or sheet_name == 'テーブル8':
            table8_sheet = wb[sheet_name]
            print(f"\nFound worksheet: '{sheet_name}'")
            break

    if not table8_sheet:
        print("\nERROR: テーブル8 worksheet not found!")
        wb.close()
        return

    # Check tables in this sheet
    print(f"\nTables in this sheet:")
    if hasattr(table8_sheet, 'tables') and table8_sheet.tables:
        for table_name, table_ref in table8_sheet.tables.items():
            if isinstance(table_ref, str):
                table_range = table_ref
            else:
                table_range = table_ref.ref

            print(f"  Table name: {table_name}")
            print(f"  Table range: {table_range}")

            # Parse range
            start_cell = table_range.split(':')[0]
            end_cell = table_range.split(':')[1]

            # Get actual data from range
            cells = table8_sheet[table_range]

            # Count non-empty rows
            non_empty_count = 0
            for i, row in enumerate(cells):
                row_values = [cell.value for cell in row]
                if any(v is not None for v in row_values):
                    non_empty_count += 1
                    if i < 5:  # Show first 5 rows
                        print(f"    Row {i}: {row_values[:3]}...")

            print(f"  Non-empty rows in table: {non_empty_count}")
    else:
        print("  No tables found in this worksheet!")
        print("\n  This might be the problem - Power Query expects a Table object")

    # Check if there's data in the sheet (even without table)
    print(f"\nChecking raw data in worksheet:")
    max_row_with_data = 0
    for i, row in enumerate(table8_sheet.iter_rows(min_row=1, max_row=10, values_only=True)):
        if any(v is not None for v in row):
            max_row_with_data = i + 1
            print(f"  Row {i+1}: {row[:5]}...")

    print(f"\n  Rows with data (first 10 checked): {max_row_with_data}")

    # Check dimensions
    print(f"\nWorksheet dimensions:")
    print(f"  Max row: {table8_sheet.max_row}")
    print(f"  Max column: {table8_sheet.max_column}")

    wb.close()

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    file1 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    file2 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2.xlsm")

    print("\n" + "="*100)
    print("DEEP INSPECTION OF テーブル8 WORKSHEET")
    print("="*100)

    print("\n[1] UPDATED FILE:")
    deep_inspect_table8_sheet(file1)

    print("\n[2] ORIGINAL FILE:")
    deep_inspect_table8_sheet(file2)

if __name__ == "__main__":
    main()
