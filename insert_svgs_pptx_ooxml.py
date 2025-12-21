#!/usr/bin/env python3
"""
Insert SVG files into PowerPoint by working with OOXML structure
"""
import os
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Emu
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
import re
import shutil
from lxml import etree

def natural_sort_key(filename):
    """Natural sorting key for filenames with numbers"""
    parts = re.split(r'(\d+)', str(filename))
    return [int(part) if part.isdigit() else part for part in parts]

def get_svg_dimensions(svg_path):
    """Extract width and height from SVG file"""
    try:
        with open(svg_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Try to find width and height attributes
        width_match = re.search(r'width="([\d.]+)(?:px)?"', content)
        height_match = re.search(r'height="([\d.]+)(?:px)?"', content)

        if width_match and height_match:
            width = float(width_match.group(1))
            height = float(height_match.group(1))
            return width, height

        # Try viewBox as fallback
        viewbox_match = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', content)
        if viewbox_match:
            width = float(viewbox_match.group(1))
            height = float(viewbox_match.group(2))
            return width, height

        return 800, 600  # Default
    except:
        return 800, 600

def add_svg_to_slide_manual(prs, slide, svg_path, left, top, width, height):
    """Manually add SVG by creating proper OOXML"""
    try:
        # Create image part in presentation using file path directly
        image_part = prs.part.package.get_or_add_image_part(str(svg_path))
        rId = slide.part.relate_to(image_part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')

        # Create picture shape XML
        svg_name = Path(svg_path).stem

        pic_xml = f'''
        <p:pic xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
                xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:svg="http://schemas.openxmlformats.org/drawingml/2006/svg">
            <p:nvPicPr>
                <p:cNvPr id="{len(slide.shapes) + 2}" name="{svg_name}"/>
                <p:cNvPicPr>
                    <a:picLocks noChangeAspect="1"/>
                </p:cNvPicPr>
                <p:nvPr/>
            </p:nvPicPr>
            <p:blipFill>
                <a:blip r:embed="{rId}"/>
                <a:stretch>
                    <a:fillRect/>
                </a:stretch>
            </p:blipFill>
            <p:spPr>
                <a:xfrm>
                    <a:off x="{int(left)}" y="{int(top)}"/>
                    <a:ext cx="{int(width)}" cy="{int(height)}"/>
                </a:xfrm>
                <a:prstGeom prst="rect">
                    <a:avLst/>
                </a:prstGeom>
            </p:spPr>
        </p:pic>
        '''

        # Parse and add to slide
        pic_element = parse_xml(pic_xml)
        slide.shapes._spTree.append(pic_element)

        return True
    except Exception as e:
        print(f"    Error details: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    # Define paths
    svg_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\1929_日特建設\0000_Project\integrated_report\pdf\追加修正依頼_2025-11-26")
    pptx_path = svg_dir / "1929_日特建設様_追加修正_JPR_2025-11-28.pptx"

    print("SVG to PowerPoint OOXML Insertion")
    print("=" * 60)

    if not pptx_path.exists():
        print(f"[ERROR] PowerPoint file not found")
        return 1

    # Get all SVG files
    svg_files = sorted(list(svg_dir.glob("*.svg")), key=natural_sort_key)

    if not svg_files:
        print(f"[ERROR] No SVG files found")
        return 1

    print(f"Found {len(svg_files)} SVG files")

    # Load PowerPoint
    print(f"Loading PowerPoint: {pptx_path.name}")
    prs = Presentation(str(pptx_path))
    initial_slides = len(prs.slides)
    print(f"  Current slides: {initial_slides}")

    # Add SVGs
    print("\nAdding SVGs to presentation...")
    added_count = 0
    failed_count = 0

    # Get slide dimensions
    slide_width = prs.slide_width
    slide_height = prs.slide_height

    for svg_file in svg_files:
        print(f"Processing: {svg_file.name}")

        # Create new blank slide
        blank_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_layout)

        # Get SVG dimensions
        svg_width, svg_height = get_svg_dimensions(svg_file)

        # Calculate position to center and fit slide
        margin = Inches(0.5)
        available_width = slide_width - (margin * 2)
        available_height = slide_height - (margin * 2)

        # Calculate scaling to fit
        scale = min(available_width / Emu(svg_width * 9525),
                   available_height / Emu(svg_height * 9525))

        final_width = Emu(svg_width * 9525 * scale)
        final_height = Emu(svg_height * 9525 * scale)

        # Center position
        left = (slide_width - final_width) / 2
        top = (slide_height - final_height) / 2

        # Add SVG
        if add_svg_to_slide_manual(prs, slide, svg_file, left, top, final_width, final_height):
            print(f"  [OK] Added to slide")
            added_count += 1
        else:
            print(f"  [FAIL] Could not add")
            failed_count += 1

    # Save
    if added_count > 0:
        output_path = svg_dir / f"{pptx_path.stem}_with_svgs_v2.pptx"
        print(f"\nSaving to: {output_path.name}")
        prs.save(str(output_path))
        print(f"  [OK] Saved")
        print(f"  Total slides: {len(prs.slides)} (was {initial_slides})")

    print("\n" + "=" * 60)
    print(f"Complete: {added_count} added, {failed_count} failed")

    return 0 if failed_count == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
