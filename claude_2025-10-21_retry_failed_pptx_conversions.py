"""
Retry failed PPTX to PDF conversions with alternative approach
Uses comtypes library as an alternative to win32com
Created: 2025-10-21
"""

import os
import sys
import time

def convert_with_comtypes(input_path, output_path):
    """
    Alternative conversion method using comtypes
    """
    try:
        import comtypes.client

        # Initialize COM
        comtypes.client.CreateObject("PowerPoint.Application")

        # Create PowerPoint application
        powerpoint = comtypes.client.CreateObject("PowerPoint.Application")
        powerpoint.Visible = 1

        # Open presentation
        presentation = powerpoint.Presentations.Open(input_path)

        # Save as PDF
        presentation.SaveAs(output_path, 32)  # 32 = ppSaveAsPDF

        # Close
        presentation.Close()
        powerpoint.Quit()

        print(f"[OK] Converted: {os.path.basename(input_path)}")
        return True

    except Exception as e:
        print(f"[ERROR] {os.path.basename(input_path)}: {str(e)}")
        return False

def convert_with_win32com_retry(input_path, output_path):
    """
    Retry with win32com with better error handling
    """
    try:
        import win32com.client
        import pythoncom

        # Initialize COM
        pythoncom.CoInitialize()

        # Create PowerPoint application
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = 1
        powerpoint.DisplayAlerts = 0  # Suppress alerts

        # Open presentation with ReadOnly flag
        presentation = powerpoint.Presentations.Open(input_path, ReadOnly=True, WithWindow=False)

        # Small delay to ensure file is fully loaded
        time.sleep(1)

        # Save as PDF
        presentation.SaveAs2(output_path, 32)  # Try SaveAs2 instead of SaveAs

        # Close
        presentation.Close()

        # Quit PowerPoint
        powerpoint.Quit()

        # Uninitialize COM
        pythoncom.CoUninitialize()

        print(f"[OK] Converted: {os.path.basename(input_path)}")
        return True

    except Exception as e:
        print(f"[ERROR] {os.path.basename(input_path)}: {str(e)}")
        try:
            pythoncom.CoUninitialize()
        except:
            pass
        return False

def main():
    """Main function to retry failed conversions"""

    output_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\pdf"

    # List of files that failed in the previous attempt
    failed_files = [
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\02．20231013\第2回コーチングとは何か②.pptx", "第2回コーチングとは何か②.pdf"),
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\06．20231110\第6回_承認する②質問する②.pptx", "第6回_承認する②質問する②.pdf"),
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\11. 20231215\第11回ツールを学ぶ①カウンセリング②.pptx", "第11回ツールを学ぶ①カウンセリング②.pdf"),
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\12. 20231222\第12回_ツールを使ったロールプレイと折り返しディスカッション.pptx", "第12回_ツールを使ったロールプレイと折り返しディスカッション.pdf"),
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\19\第19回_自分のスタイルを作る.pptx", "第19回_自分のスタイルを作る.pdf"),
        (r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9000_コーチング\コーチ研修小篠様\19\第20回_コーチングマラソン①.pptx", "第20回_コーチングマラソン①.pdf")
    ]

    print(f"Retrying conversion of {len(failed_files)} failed files...")
    print(f"Output directory: {output_dir}\n")

    successful = 0
    still_failed = 0

    for i, (pptx_file, pdf_filename) in enumerate(failed_files, 1):
        print(f"\n[{i}/{len(failed_files)}] Retrying: {os.path.basename(pptx_file)}")

        # Check if file exists
        if not os.path.exists(pptx_file):
            print(f"[ERROR] File not found: {pptx_file}")
            still_failed += 1
            continue

        pdf_path = os.path.join(output_dir, pdf_filename)

        # Check if PDF already exists
        if os.path.exists(pdf_path):
            print(f"[SKIP] PDF already exists: {pdf_filename}")
            successful += 1
            continue

        # Try conversion with improved win32com method
        print("Attempting conversion with improved method...")
        if convert_with_win32com_retry(pptx_file, pdf_path):
            successful += 1
        else:
            # If win32com fails, try comtypes
            print("Trying alternative method with comtypes...")

            # Check if comtypes is installed
            try:
                import comtypes.client
                if convert_with_comtypes(pptx_file, pdf_path):
                    successful += 1
                else:
                    still_failed += 1
            except ImportError:
                print("comtypes not installed. Install with: pip install comtypes")
                still_failed += 1

        # Small delay between conversions
        time.sleep(2)

    # Summary
    print(f"\n{'='*50}")
    print(f"Retry Complete!")
    print(f"Total files retried: {len(failed_files)}")
    print(f"Successful: {successful}")
    print(f"Still failed: {still_failed}")
    print(f"Output directory: {output_dir}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()