"""
Quick verification of Table 8 status
Created: 2025-11-17
"""

import win32com.client
import sys
import os

def check_table8(file_path):
    """Quick check if Table8 exists and has data"""

    print(f"\nAnalyzing: {os.path.basename(file_path)}")
    print("="*80)

    excel = None
    wb = None

    try:
        # Create Excel application
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False

        # Open workbook
        wb = excel.Workbooks.Open(file_path, ReadOnly=True)

        # Search for Table8 in all sheets
        table8_found = False

        for ws in wb.Worksheets:
            sheet_name = ws.Name

            # Check for ListObjects (tables)
            if ws.ListObjects.Count > 0:
                for tbl in ws.ListObjects:
                    table_name = tbl.Name

                    if 'table8' in table_name.lower() or table_name == 'テーブル8':
                        table8_found = True
                        row_count = tbl.ListRows.Count

                        print(f"\nFOUND: {table_name} in sheet '{sheet_name}'")
                        print(f"Row count: {row_count}")

                        if row_count > 0:
                            print(f"STATUS: HAS DATA ({row_count} rows)")
                            return True, row_count
                        else:
                            print(f"STATUS: EMPTY (0 rows)")
                            return True, 0

        if not table8_found:
            print("\nWARNING: Table8 not found")
            return False, 0

    except Exception as e:
        print(f"Error: {e}")
        return None, None

    finally:
        if wb:
            wb.Close(False)
        if excel:
            excel.Quit()

    return False, 0

if __name__ == "__main__":
    file1 = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm"
    file2 = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\ROIC_Current_1+2_ranking_ver.2.xlsm"

    print("\n" + "="*80)
    print("VERIFYING TABLE8 STATUS")
    print("="*80)

    print("\n[1] UPDATED FILE (after changes):")
    found1, rows1 = check_table8(file1)

    print("\n[2] ORIGINAL FILE (before changes):")
    found2, rows2 = check_table8(file2)

    print("\n" + "="*80)
    print("COMPARISON SUMMARY")
    print("="*80)
    print(f"Updated file: {rows1 if found1 else 'Not found'} rows")
    print(f"Original file: {rows2 if found2 else 'Not found'} rows")

    if found1 and found2:
        if rows1 == 0 and rows2 > 0:
            print("\nCONFIRMED: Table8 became empty after update!")
        elif rows1 > 0:
            print("\nOK: Table8 has data")
