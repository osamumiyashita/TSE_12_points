"""
Inspect worksheet tables in Excel workbook
Created: 2025-11-17
Purpose: Find why テーブル8 is empty - inspect source data
"""

import openpyxl
import sys
import os

def inspect_tables(file_path):
    """Inspect all tables in workbook"""

    print(f"\n{'='*100}")
    print(f"INSPECTING: {os.path.basename(file_path)}")
    print(f"{'='*100}")

    try:
        # Load workbook (data_only=True to see values, not formulas)
        wb = openpyxl.load_workbook(file_path, data_only=True)

        print(f"\nWorksheets: {len(wb.sheetnames)}")

        table8_info = None

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]

            # Check for tables in this sheet
            if hasattr(ws, 'tables') and ws.tables:
                print(f"\n[{sheet_name}] has {len(ws.tables)} tables:")

                for table_name, table_ref in ws.tables.items():
                    # Get table range (table_ref might be string or object)
                    if isinstance(table_ref, str):
                        table_range = table_ref
                    else:
                        table_range = table_ref.ref

                    # Count rows (minus header)
                    min_row = openpyxl.utils.cell.coordinate_from_string(table_range.split(':')[0])[1]
                    max_row = openpyxl.utils.cell.coordinate_from_string(table_range.split(':')[1])[1]
                    row_count = max_row - min_row  # Excluding header

                    marker = ""
                    if 'テーブル8' in table_name or 'Table8' in table_name or table_name == 'テーブル8':
                        marker = " *** TABLE8! ***"
                        table8_info = {
                            'sheet': sheet_name,
                            'range': table_range,
                            'rows': row_count
                        }

                    print(f"  - {table_name}: {table_range} ({row_count} data rows){marker}")

                    # If it's Table8, show first few rows
                    if marker:
                        print(f"\n    First 3 rows of data:")
                        cells = ws[table_range]
                        for i, row in enumerate(cells[:4]):  # Header + 3 data rows
                            row_values = [cell.value for cell in row]
                            row_label = "Header" if i == 0 else f"Row {i}"
                            print(f"      {row_label}: {row_values[:5]}...")  # First 5 columns

        wb.close()

        return table8_info

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    file1 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    file2 = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2.xlsm")

    print("\n" + "="*100)
    print("TABLE INSPECTION")
    print("="*100)

    print("\n[1] UPDATED FILE (テーブル8 should be empty):")
    table8_updated = inspect_tables(file1)

    print("\n[2] ORIGINAL FILE (テーブル8 should have data):")
    table8_original = inspect_tables(file2)

    # Comparison
    print("\n" + "="*100)
    print("COMPARISON")
    print("="*100)

    if table8_updated and table8_original:
        print(f"\nUpdated file: {table8_updated['rows']} rows in テーブル8")
        print(f"Original file: {table8_original['rows']} rows in テーブル8")

        if table8_updated['rows'] == 0 and table8_original['rows'] > 0:
            print("\n*** CONFIRMED: テーブル8 became empty after update! ***")
        elif table8_updated['rows'] > 0:
            print("\n*** UNEXPECTED: テーブル8 has data in updated file! ***")
    else:
        print("\nCould not find テーブル8 in one or both files")

if __name__ == "__main__":
    main()
