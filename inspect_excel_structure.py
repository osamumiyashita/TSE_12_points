import openpyxl
import os
import sys

file_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\ROIC_Current_1+2_ranking_ver.2_2025-09-29.xlsm"

def analyze_excel(path):
    print(f"Analyzing: {path}")
    if not os.path.exists(path):
        print("File not found.")
        return

    try:
        # Load workbook in read-only mode for performance
        # keep_vba=True might be needed if macro enabled, but for data inspection False is safer/faster
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        
        with open("structure_report.txt", "w", encoding="utf-8") as f:
            f.write(f"Analyzing: {path}\n")
            
            f.write("\n--- Sheets ---\n")
            for sheet_name in wb.sheetnames:
                f.write(f"- {sheet_name}\n")
                
            f.write("\n--- Sheet Content Preview ---\n")
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                f.write(f"\n[Sheet: {sheet_name}]\n")
                
                rows_iter = ws.iter_rows(min_row=1, max_row=5, values_only=True)
                try:
                    for i, row in enumerate(rows_iter):
                        if any(cell is not None for cell in row):
                            # Convert to string to avoid encoding issues
                            row_str = str(list(row)[:10]) 
                            f.write(f"Row {i+1}: {row_str}...\n")
                except Exception as e:
                    f.write(f"Error reading rows: {e}\n")

            f.write("\n--- Defined Names (Global) ---\n")
            try:
                # In read-only mode or newer openpyxl, defined_names might be complex
                # We try to iterate if possible
                if hasattr(wb, 'defined_names'):
                    # openpyxl 3.1+ interface
                    if hasattr(wb.defined_names, 'definedName'):
                        for name in list(wb.defined_names.definedName)[:50]:
                             f.write(f"Name: {name.name}, RefersTo: {name.value}\n")
                    # Fallback for dict-like
                    elif hasattr(wb.defined_names, 'items'):
                         for key, value in list(wb.defined_names.items())[:50]:
                             f.write(f"Name: {key}, RefersTo: {value}\n")
                    else:
                        f.write(f"Defined Names type: {type(wb.defined_names)}\n")
            except Exception as e:
                f.write(f"Error reading defined names: {e}\n")
        
        wb.close()
        print("Report written to structure_report.txt")
        
    except Exception as e:
        print(f"Error loading workbook: {e}")
        # traceback
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_excel(file_path)
