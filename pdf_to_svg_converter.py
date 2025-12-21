import fitz
import os
from pathlib import Path

# PDF file path
pdf_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\3174_ハピネス・アンド・デイ\data\text\ir\決算説明会\FY2025.08.4Q\20251030004.pdf"

# Open the PDF
doc = fitz.open(pdf_path)

# Get the directory where the PDF is located
pdf_dir = os.path.dirname(pdf_path)
pdf_name = Path(pdf_path).stem

# Create svg subdirectory
svg_dir = os.path.join(pdf_dir, "svg")
os.makedirs(svg_dir, exist_ok=True)

print(f"Converting {len(doc)} pages to SVG...")

# Convert each page to SVG
for page_num in range(len(doc)):
    page = doc[page_num]

    # Create SVG filename (page numbers start from 1 for human readability)
    svg_filename = f"{pdf_name}_page_{page_num + 1:03d}.svg"
    svg_path = os.path.join(svg_dir, svg_filename)

    # Convert page to SVG
    svg_text = page.get_svg_image()

    # Save SVG file
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_text)

    print(f"Created: {svg_filename}")

# Store page count before closing
page_count = len(doc)
doc.close()
print(f"\nCompleted! Created {page_count} SVG files in {svg_dir}")
