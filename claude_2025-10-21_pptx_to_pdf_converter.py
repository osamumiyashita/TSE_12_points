"""
PowerPoint to PDF Converter
Converts all PPTX files to PDF format using Windows COM automation
Created: 2025-10-21
"""

import os
import sys
import win32com.client
from pathlib import Path

def convert_pptx_to_pdf(input_path, output_path):
    """
    Convert a single PowerPoint file to PDF

    Args:
        input_path (str): Full path to input PPTX file
        output_path (str): Full path to output PDF file

    Returns:
        bool: True if successful, False otherwise
    """
    powerpoint = None
    presentation = None

    try:
        # Check if file exists
        if not os.path.exists(input_path):
            print(f"[ERROR] File not found: {input_path}")
            return False

        # Create PowerPoint application object
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = 1  # Make PowerPoint visible (optional)

        # Open the presentation - use absolute path
        abs_input = os.path.abspath(input_path)
        presentation = powerpoint.Presentations.Open(abs_input, WithWindow=False)

        # Save as PDF (formatType=32 for PDF)
        presentation.SaveAs(output_path, 32)

        print(f"[OK] Converted: {os.path.basename(input_path)}")
        return True

    except Exception as e:
        print(f"[ERROR] Converting {os.path.basename(input_path)}: {str(e)}")
        return False

    finally:
        # Clean up
        try:
            if presentation:
                presentation.Close()
        except:
            pass
        try:
            if powerpoint:
                powerpoint.Quit()
        except:
            pass

def main():
    """Main function to convert all PPTX files"""

    # Define directories
    source_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様"
    output_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\pdf"

    # List of PPTX files to convert
    pptx_files = [
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\01．20231006\資料\事後送付資料\第1回コーチングとは何か①_コーチング研修.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\02．20231013\第2回コーチングとは何か②.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\03．20231020\第3回聴く①コーチのベースを作る.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\04．20231027\第4回承認する①質問する①.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\05．20231103\第5回フィードバック①聴く②.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\06．20231110\第6回_承認する②質問する②.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\07．20231117\第7回_承認する③質問する③.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\08．20231124\第8回_コーチング概要の最終回.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\09.  20231201\第9回_カウンセリングの基本.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\10.  20231208\第10回_話すことの基本.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\11. 20231215\第11回ツールを学ぶ①カウンセリング②.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\12. 20231222\第12回_ツールを使ったロールプレイと折り返しディスカッション.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\13. 20231229\第13回_マネジメントの基本とコンサルタント業のこと.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\14\第14回_評価と部下育成.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\15\第15回_リーダーシップ.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\16\第16回_ハラスメント研修.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\16\第17回_メンタルヘルス_採用_キャリアなど.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\17\第17回_メンタルヘルス_採用_キャリアなど.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\18\第18回_子育て_ファシリテーション.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\19\第19回_自分のスタイルを作る.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\19\第20回_コーチングマラソン①.pptx",
        r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\コーチング鬼十則.pptx"
    ]

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Statistics
    total_files = len(pptx_files)
    successful = 0
    failed = 0

    print(f"Starting conversion of {total_files} PPTX files to PDF...")
    print(f"Output directory: {output_dir}\n")

    # Convert each file
    for i, pptx_file in enumerate(pptx_files, 1):
        print(f"[{i}/{total_files}] Processing: {os.path.basename(pptx_file)}")

        # Generate output filename
        pdf_filename = os.path.basename(pptx_file).replace('.pptx', '.pdf')
        pdf_path = os.path.join(output_dir, pdf_filename)

        # Convert
        if convert_pptx_to_pdf(pptx_file, pdf_path):
            successful += 1
        else:
            failed += 1

    # Summary
    print(f"\n{'='*50}")
    print(f"Conversion Complete!")
    print(f"Total files: {total_files}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Output directory: {output_dir}")
    print(f"{'='*50}")

if __name__ == "__main__":
    try:
        # Check if pywin32 is installed
        import win32com.client
    except ImportError:
        print("Error: pywin32 is required for this script.")
        print("Please install it using: pip install pywin32")
        sys.exit(1)

    main()