#!/usr/bin/env python3
"""
PDF to Markdown converter using pdfminer.six
Extracts text from PDF and saves as markdown file
"""

import os
import sys
from pathlib import Path
from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
from io import StringIO


def extract_pdf_to_markdown(pdf_path, output_path=None):
    """
    Extract text from PDF and save as markdown file

    Args:
        pdf_path: Path to input PDF file
        output_path: Path to output markdown file (optional)
    """
    # Convert to Path object
    pdf_path = Path(pdf_path)

    # Check if PDF exists
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Generate output path if not specified
    if output_path is None:
        output_path = pdf_path.with_suffix('.md')
    else:
        output_path = Path(output_path)

    print(f"Extracting text from: {pdf_path}")
    print(f"Output will be saved to: {output_path}")

    # Create StringIO object to capture extracted text
    output_string = StringIO()

    try:
        # Open PDF file
        with open(pdf_path, 'rb') as pdf_file:
            # Set LAParams for better text extraction
            laparams = LAParams(
                line_overlap=0.5,
                char_margin=2.0,
                word_margin=0.1,
                boxes_flow=0.5,
                detect_vertical=True,
                all_texts=True
            )

            # Extract text
            extract_text_to_fp(
                pdf_file,
                output_string,
                laparams=laparams,
                output_type='text',
                codec='utf-8'
            )

        # Get the extracted text
        extracted_text = output_string.getvalue()

        # Clean up the text
        # Remove excessive blank lines
        lines = extracted_text.split('\n')
        cleaned_lines = []
        prev_blank = False

        for line in lines:
            if line.strip():
                cleaned_lines.append(line)
                prev_blank = False
            elif not prev_blank:
                cleaned_lines.append('')
                prev_blank = True

        cleaned_text = '\n'.join(cleaned_lines)

        # Create markdown content with header
        md_content = f"""# {pdf_path.stem}

*Extracted from: {pdf_path.name}*

---

{cleaned_text}
"""

        # Write to markdown file
        with open(output_path, 'w', encoding='utf-8') as md_file:
            md_file.write(md_content)

        print(f"Successfully extracted text to: {output_path}")
        print(f"  - Total characters extracted: {len(cleaned_text)}")
        print(f"  - Total lines: {len(cleaned_lines)}")

        return output_path

    except Exception as e:
        print(f"Error extracting PDF: {str(e)}")
        raise
    finally:
        output_string.close()


def main():
    """Main function to handle command line execution"""
    # Target PDF file
    pdf_file = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\3083_star-seeds\1100_Excel\3083_starseeds_analystreport_20250922p.pdf"

    try:
        # Extract PDF to markdown
        output_file = extract_pdf_to_markdown(pdf_file)
        print(f"\nExtraction complete!")
        print(f"  Markdown file created: {output_file}")

    except Exception as e:
        print(f"\nExtraction failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()