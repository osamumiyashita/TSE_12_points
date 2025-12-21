#!/usr/bin/env python3
"""
Convert PDF files to SVG format
"""
import os
import sys
from pathlib import Path

def convert_pdf_to_svg_inkscape(pdf_path, svg_path):
    """Convert PDF to SVG using Inkscape"""
    import subprocess
    try:
        subprocess.run([
            'inkscape',
            '--pdf-poppler',
            '--export-type=svg',
            f'--export-filename={svg_path}',
            pdf_path
        ], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Inkscape conversion failed: {e}")
        return False

def convert_pdf_to_svg_pymupdf(pdf_path, svg_path):
    """Convert PDF to SVG using PyMuPDF"""
    try:
        import fitz  # PyMuPDF

        pdf_document = fitz.open(pdf_path)

        # For multi-page PDFs, we'll create separate SVGs or combine them
        if len(pdf_document) == 1:
            # Single page
            page = pdf_document[0]
            svg_text = page.get_svg_image()
            with open(svg_path, 'w', encoding='utf-8') as f:
                f.write(svg_text)
        else:
            # Multiple pages - combine vertically
            svg_parts = []
            total_height = 0
            max_width = 0

            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                rect = page.rect
                max_width = max(max_width, rect.width)
                total_height += rect.height

            # Create combined SVG
            svg_content = f'<svg xmlns="http://www.w3.org/2000/svg" width="{max_width}" height="{total_height}">\n'

            current_y = 0
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                page_svg = page.get_svg_image()

                # Extract the content between <svg> tags
                start_idx = page_svg.find('<svg')
                end_idx = page_svg.rfind('</svg>')

                if start_idx != -1 and end_idx != -1:
                    # Get content after opening svg tag
                    content_start = page_svg.find('>', start_idx) + 1
                    page_content = page_svg[content_start:end_idx]

                    # Wrap in a group with vertical offset
                    svg_content += f'  <g transform="translate(0, {current_y})">\n'
                    svg_content += page_content
                    svg_content += '  </g>\n'

                    current_y += page.rect.height

            svg_content += '</svg>'

            with open(svg_path, 'w', encoding='utf-8') as f:
                f.write(svg_content)

        pdf_document.close()
        return True
    except ImportError:
        print("PyMuPDF (fitz) not available")
        return False
    except Exception as e:
        print(f"PyMuPDF conversion failed: {e}")
        return False

def convert_pdf_to_svg(pdf_path, svg_path):
    """Try multiple methods to convert PDF to SVG"""
    pdf_path = str(pdf_path)
    svg_path = str(svg_path)

    print(f"Converting: {os.path.basename(pdf_path)}")

    # Try PyMuPDF first (faster and more reliable)
    if convert_pdf_to_svg_pymupdf(pdf_path, svg_path):
        print(f"  [OK] Converted successfully using PyMuPDF")
        return True

    # Try Inkscape as fallback
    if convert_pdf_to_svg_inkscape(pdf_path, svg_path):
        print(f"  [OK] Converted successfully using Inkscape")
        return True

    print(f"  [FAIL] Failed to convert {os.path.basename(pdf_path)}")
    return False

def main():
    # Define the base directory and PDF files
    base_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\1929_日特建設\0000_Project\integrated_report\pdf\追加修正依頼_2025-11-26")

    pdf_files = [
        "P151.-152.pdf",
        "P.61-62.pdf",
        "P.113-114.pdf",
        "P.115-116.pdf",
        "P.117-118.pdf",
        "P.125-126.pdf",
        "P.133-134.pdf",
        "P59-60.pdf"
    ]

    print("PDF to SVG Conversion")
    print("=" * 50)

    success_count = 0
    fail_count = 0

    for pdf_file in pdf_files:
        pdf_path = base_dir / pdf_file

        if not pdf_path.exists():
            print(f"[FAIL] File not found: {pdf_file}")
            fail_count += 1
            continue

        # Create SVG filename (replace .pdf with .svg)
        svg_file = pdf_file.replace('.pdf', '.svg')
        svg_path = base_dir / svg_file

        if convert_pdf_to_svg(pdf_path, svg_path):
            success_count += 1
        else:
            fail_count += 1

    print("=" * 50)
    print(f"Conversion complete: {success_count} successful, {fail_count} failed")

    if fail_count > 0:
        print("\nNote: Install PyMuPDF for better conversion:")
        print("  pip install PyMuPDF")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
