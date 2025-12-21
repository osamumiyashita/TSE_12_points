#!/usr/bin/env python3
"""
Insert SVG files directly into PowerPoint presentation
One SVG per page, in sequential order by filename
"""
import os
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
import re

def get_svg_reference_name(svg_path):
    """Extract the base reference name from SVG filename (e.g., P59-60 from P59-60.svg)"""
    return Path(svg_path).stem

def find_existing_svg_references(prs):
    """Find which SVG files are already referenced in the presentation"""
    existing_refs = set()

    for slide in prs.slides:
        # Check slide notes
        if slide.has_notes_slide:
            notes_text = slide.notes_slide.notes_text_frame.text
            matches = re.findall(r'P[\d\.\-]+', notes_text)
            existing_refs.update(matches)

        # Check text in shapes
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text
                matches = re.findall(r'P[\d\.\-]+', text)
                existing_refs.update(matches)

            # Check shape name
            if hasattr(shape, "name"):
                matches = re.findall(r'P[\d\.\-]+', shape.name)
                existing_refs.update(matches)

    return existing_refs

def natural_sort_key(filename):
    """Natural sorting key for filenames with numbers"""
    parts = re.split(r'(\d+)', str(filename))
    return [int(part) if part.isdigit() else part for part in parts]

def insert_svg_to_slide(prs, svg_path):
    """Insert an SVG directly into a new slide"""
    # Use blank slide layout
    blank_layout = prs.slide_layouts[6]  # Blank layout
    slide = prs.slides.add_slide(blank_layout)

    # Get slide dimensions
    slide_width = prs.slide_width
    slide_height = prs.slide_height

    # Add SVG to slide
    # Position it to fill most of the slide with some margin
    left = Inches(0.5)
    top = Inches(0.5)
    width = slide_width - Inches(1)
    height = slide_height - Inches(1)

    try:
        # Insert SVG directly as a picture
        pic = slide.shapes.add_picture(
            str(svg_path),
            left,
            top,
            width=width
        )

        # Add SVG filename as reference in shape name
        svg_name = Path(svg_path).stem
        pic.name = svg_name

        # Add text box with filename at top
        textbox = slide.shapes.add_textbox(
            Inches(0.3), Inches(0.1), Inches(3), Inches(0.3)
        )
        text_frame = textbox.text_frame
        text_frame.text = svg_name

        return True
    except Exception as e:
        print(f"  [ERROR] Failed to add SVG to slide: {e}")
        return False

def main():
    # Define paths
    svg_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\1929_日特建設\0000_Project\integrated_report\pdf\追加修正依頼_2025-11-26")
    pptx_path = svg_dir / "1929_日特建設様_追加修正_JPR_2025-11-28.pptx"

    print("SVG to PowerPoint Direct Insertion")
    print("=" * 60)

    # Check if PPTX exists
    if not pptx_path.exists():
        print(f"[ERROR] PowerPoint file not found: {pptx_path}")
        return 1

    # Get all SVG files in directory
    svg_files = sorted(list(svg_dir.glob("*.svg")), key=natural_sort_key)

    if not svg_files:
        print(f"[ERROR] No SVG files found in: {svg_dir}")
        return 1

    print(f"Found {len(svg_files)} SVG files in directory")

    # Load PowerPoint presentation
    print(f"Loading PowerPoint: {pptx_path.name}")
    prs = Presentation(str(pptx_path))
    print(f"  Current slides: {len(prs.slides)}")

    # Find existing SVG references
    print("Checking for existing SVG references...")
    existing_refs = find_existing_svg_references(prs)
    print(f"  Found {len(existing_refs)} existing references: {sorted(existing_refs)}")

    # Determine which SVGs need to be added
    svgs_to_add = []
    for svg_file in svg_files:
        svg_ref = get_svg_reference_name(svg_file)
        if svg_ref not in existing_refs:
            svgs_to_add.append(svg_file)

    print(f"\nSVGs to add: {len(svgs_to_add)}")
    for svg in svgs_to_add:
        print(f"  - {svg.name}")

    if not svgs_to_add:
        print("\n[INFO] All SVGs are already in the presentation!")
        return 0

    # Add missing SVGs to presentation
    print("\nAdding SVGs to presentation...")
    added_count = 0
    failed_count = 0

    for svg_file in svgs_to_add:
        print(f"Processing: {svg_file.name}")

        # Insert SVG directly
        if insert_svg_to_slide(prs, svg_file):
            print(f"  [OK] Added to new slide")
            added_count += 1
        else:
            print(f"  [FAIL] Could not add to slide")
            failed_count += 1

    # Save updated presentation
    if added_count > 0:
        output_path = svg_dir / f"{pptx_path.stem}_with_svgs.pptx"
        print(f"\nSaving updated presentation to: {output_path.name}")
        prs.save(str(output_path))
        print(f"  [OK] Saved successfully")
        print(f"  Total slides now: {len(prs.slides)}")

    print("\n" + "=" * 60)
    print(f"Complete: {added_count} added, {failed_count} failed")

    return 0 if failed_count == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
