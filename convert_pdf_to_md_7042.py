#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert PDF files to Markdown using pdfminer.six
For 7042_アクセスグループ・ホールディングス kabutan_kessantanshin PDFs
"""

import os
import sys
from pathlib import Path
from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
from io import StringIO
import re


def clean_text(text):
    """Clean and format extracted text for Markdown"""
    # Remove excessive whitespace while preserving paragraph breaks
    lines = text.split('\n')
    cleaned_lines = []

    for line in lines:
        # Remove leading/trailing whitespace
        line = line.strip()

        # Skip empty lines but keep one for paragraph breaks
        if not line:
            if cleaned_lines and cleaned_lines[-1] != '':
                cleaned_lines.append('')
            continue

        # Add the cleaned line
        cleaned_lines.append(line)

    # Join lines and clean up multiple blank lines
    text = '\n'.join(cleaned_lines)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text


def pdf_to_markdown(pdf_path, output_path):
    """Convert a single PDF file to Markdown"""
    try:
        print(f"Processing: {pdf_path.name}")

        # Create LAParams for better text extraction
        laparams = LAParams(
            line_overlap=0.5,
            char_margin=2.0,
            word_margin=0.1,
            boxes_flow=0.5,
            detect_vertical=False,
            all_texts=True
        )

        # Extract text from PDF
        output_string = StringIO()
        with open(pdf_path, 'rb') as pdf_file:
            extract_text_to_fp(
                pdf_file,
                output_string,
                laparams=laparams,
                output_type='text',
                codec='utf-8'
            )

        # Get the extracted text
        text = output_string.getvalue()

        # Clean and format the text
        text = clean_text(text)

        # Create Markdown content
        md_content = f"# {pdf_path.stem}\n\n"
        md_content += f"**Source PDF**: {pdf_path.name}\n\n"
        md_content += "---\n\n"
        md_content += text

        # Write to Markdown file
        with open(output_path, 'w', encoding='utf-8') as md_file:
            md_file.write(md_content)

        print(f"  [OK] Converted to: {output_path.name}")
        return True

    except Exception as e:
        print(f"  [ERROR] Error processing {pdf_path.name}: {str(e)}")
        return False


def main():
    """Main function to process all PDFs in the directory"""
    # Define paths
    pdf_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\7042_アクセスグループ・ホールディングス\data\pdf\kabutan_kessantanshin")

    # Create output directory for Markdown files
    md_dir = pdf_dir.parent / "markdown" / "kabutan_kessantanshin"
    md_dir.mkdir(parents=True, exist_ok=True)

    # Check if PDF directory exists
    if not pdf_dir.exists():
        print(f"Error: Directory not found: {pdf_dir}")
        sys.exit(1)

    # Get all PDF files
    pdf_files = list(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDF files found in: {pdf_dir}")
        sys.exit(1)

    print(f"Found {len(pdf_files)} PDF files to convert")
    print(f"Output directory: {md_dir}\n")

    # Process each PDF
    success_count = 0
    error_count = 0

    for pdf_path in sorted(pdf_files):
        # Create output path with .md extension
        md_path = md_dir / f"{pdf_path.stem}.md"

        # Convert PDF to Markdown
        if pdf_to_markdown(pdf_path, md_path):
            success_count += 1
        else:
            error_count += 1

    # Print summary
    print("\n" + "="*50)
    print(f"Conversion complete!")
    print(f"  Successfully converted: {success_count} files")
    if error_count > 0:
        print(f"  Failed: {error_count} files")
    print(f"  Output directory: {md_dir}")
    print("="*50)


if __name__ == "__main__":
    main()