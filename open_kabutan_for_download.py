"""
Open Kabutan page in browser for manual PDF download
This script opens the Kabutan finance page where you can see and download the PDFs
"""
import webbrowser
import os
import time

def open_kabutan_and_show_pdfs():
    company_code = '7042'

    # Output directory
    output_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\7042_アクセスグループ・ホールディングス\data\pdf\kabutan_kessantanshin"

    print("="*70)
    print("Kabutan PDF Download Helper")
    print("="*70)
    print(f"\nOpening Kabutan page for company {company_code}...")
    print(f"\nSave PDFs to:\n{output_dir}\n")

    # URLs to open
    urls = [
        f"https://kabutan.jp/stock/finance?code={company_code}",
        f"https://kabutan.jp/stock/?code={company_code}&mode=k",
    ]

    # Open URLs in browser
    for url in urls:
        print(f"Opening: {url}")
        webbrowser.open(url)
        time.sleep(2)  # Wait between opens

    print("\n" + "="*70)
    print("NAMING CONVENTION FOR PDFs:")
    print("="*70)
    print("\nPlease save PDFs with these names:\n")

    # List expected filenames
    pdf_names = [
        ("FY2025 Q2 (2024/11/14)", "7042_FY2025_Q2_20241114.pdf"),
        ("FY2025 Q1 (2024/08/14)", "7042_FY2025_Q1_20240814.pdf"),
        ("FY2024 Full (2024/05/15)", "7042_FY2024_Full_20240515.pdf"),
        ("FY2024 Q3 (2024/02/14)", "7042_FY2024_Q3_20240214.pdf"),
        ("FY2024 Q2 (2023/11/14)", "7042_FY2024_Q2_20231114.pdf"),
        ("FY2024 Q1 (2023/08/14)", "7042_FY2024_Q1_20230814.pdf"),
        ("FY2023 Full (2023/05/15)", "7042_FY2023_Full_20230515.pdf"),
        ("FY2023 Q3 (2023/02/14)", "7042_FY2023_Q3_20230214.pdf"),
        ("FY2023 Q2 (2022/11/14)", "7042_FY2023_Q2_20221114.pdf"),
        ("FY2023 Q1 (2022/08/11)", "7042_FY2023_Q1_20220811.pdf"),
    ]

    for desc, filename in pdf_names:
        filepath = os.path.join(output_dir, filename)
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            if size > 5000:
                print(f"✓ {desc:25s} -> {filename} (EXISTS: {size:,} bytes)")
            else:
                print(f"⚠ {desc:25s} -> {filename} (PLACEHOLDER)")
        else:
            print(f"✗ {desc:25s} -> {filename} (MISSING)")

    print("\n" + "="*70)
    print("INSTRUCTIONS:")
    print("="*70)
    print("1. The Kabutan page should now be open in your browser")
    print("2. Look for the purple/pink boxes with '決算短信' (Kessan Tanshin)")
    print("3. Click on the PDF links to download")
    print("4. Save them with the filenames shown above")
    print(f"5. Save to: {output_dir}")

    # Open the output directory
    print(f"\n6. Opening the output directory...")
    os.startfile(output_dir)

if __name__ == "__main__":
    open_kabutan_and_show_pdfs()