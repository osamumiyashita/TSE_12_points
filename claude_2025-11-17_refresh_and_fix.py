"""
Refresh Power Queries and save fixed file
Created: 2025-11-17
Purpose: Fix テーブル8 by refreshing all Power Queries
"""

import win32com.client
import os
import time

def refresh_all_queries(file_path, output_path):
    """Refresh all Power Queries in workbook and save"""

    print(f"\n{'='*100}")
    print(f"REFRESHING POWER QUERIES")
    print(f"{'='*100}")
    print(f"\nInput:  {os.path.basename(file_path)}")
    print(f"Output: {os.path.basename(output_path)}")

    excel = None
    wb = None

    try:
        # Create Excel application
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = True  # Make visible so we can see progress
        excel.DisplayAlerts = False

        print("\nOpening workbook...")
        wb = excel.Workbooks.Open(file_path)

        print("Refreshing all queries...")

        # Refresh all connections (includes Power Query)
        wb.RefreshAll()

        # Wait for refresh to complete
        print("Waiting for refresh to complete...")
        time.sleep(5)  # Give it some time

        # Calculate to ensure formulas update
        excel.CalculateFull()

        print("\nSaving fixed file...")
        wb.SaveAs(output_path)

        print("\n*** SUCCESS! File saved ***")

        return True

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        if wb:
            wb.Close(False)
        if excel:
            excel.Quit()

def verify_fix(file_path):
    """Verify that Table8 now has data"""

    print(f"\n{'='*100}")
    print(f"VERIFYING FIX")
    print(f"{'='*100}")

    excel = None
    wb = None

    try:
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False

        wb = excel.Workbooks.Open(file_path, ReadOnly=True)

        # Find Table8
        for ws in wb.Worksheets:
            if ws.ListObjects.Count > 0:
                for tbl in ws.ListObjects:
                    if 'table8' in tbl.Name.lower() or tbl.Name == 'テーブル8':
                        row_count = tbl.ListRows.Count
                        print(f"\nFound: {tbl.Name} in sheet '{ws.Name}'")
                        print(f"Row count: {row_count}")

                        if row_count > 0:
                            print(f"\n✓✓✓ VERIFICATION SUCCESSFUL! テーブル8 has {row_count} rows ✓✓✓")
                            return True, row_count
                        else:
                            print(f"\n✗✗✗ VERIFICATION FAILED! テーブル8 is still empty ✗✗✗")
                            return False, 0

        print("\n? Table8 not found")
        return False, 0

    except Exception as e:
        print(f"Error during verification: {e}")
        return None, None

    finally:
        if wb:
            wb.Close(False)
        if excel:
            excel.Quit()

def main():
    base_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

    input_file = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー.xlsm")
    output_file = os.path.join(base_path, "ROIC_Current_1+2_ranking_ver.2 のコピー_fixed.xlsm")

    print("\n" + "="*100)
    print("FIX TABLE8 - REFRESH POWER QUERIES")
    print("="*100)

    # Refresh and save
    success = refresh_all_queries(input_file, output_file)

    if success:
        # Verify the fix
        time.sleep(2)
        verified, row_count = verify_fix(output_file)

        if verified:
            print("\n" + "="*100)
            print("✓✓✓ FIX COMPLETED AND VERIFIED! ✓✓✓")
            print("="*100)
            print(f"\nFixed file saved to:")
            print(f"  {output_file}")
            print(f"\nテーブル8 now has {row_count} rows of data!")
        else:
            print("\n" + "="*100)
            print("✗ FIX INCOMPLETE - Please check manually")
            print("="*100)
    else:
        print("\n" + "="*100)
        print("✗ FIX FAILED")
        print("="*100)

if __name__ == "__main__":
    main()
