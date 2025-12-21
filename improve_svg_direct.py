# -*- coding: utf-8 -*-
"""
Direct collaboration with Gemini to improve the PBR SVG visualization
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def improve_svg_with_gemini():
    """Use Gemini to analyze and improve the SVG"""

    try:
        import google.generativeai as genai
    except ImportError:
        print("Installing required package...")
        os.system("pip install google-generativeai")
        import google.generativeai as genai

    # Configure Gemini
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("Error: GOOGLE_API_KEY not found in .env file")
        print("Please add your Google AI API key to .env file:")
        print("GOOGLE_API_KEY=your_key_here")
        return

    genai.configure(api_key=api_key)

    # Read current SVG
    svg_path = Path(__file__).parent / "pbr_task_relationship.svg"
    with open(svg_path, 'r', encoding='utf-8') as f:
        current_svg = f.read()

    print("=" * 60)
    print("Starting Gemini-powered SVG improvement...")
    print("=" * 60)

    # Use Gemini to create improved SVG
    model = genai.GenerativeModel('gemini-2.0-flash-exp')

    prompt = f"""You are an expert SVG designer. Analyze and improve this Japanese business presentation SVG about PBR (Price-to-Book Ratio).

Current SVG:
{current_svg}

Please create a MUCH MORE VISUALLY APPEALING version with:

1. GRADIENTS: Use linear/radial gradients for depth
   - Blue boxes should have gradient from #1e3a8a to #2563eb
   - Purple boxes should have nice gradient
   - Add subtle background gradients

2. SHADOWS: Add drop shadows for 3D effect
   - Box shadows: filter with feGaussianBlur
   - Text shadows where appropriate

3. BETTER COLORS:
   - More vibrant, professional color scheme
   - Better contrast
   - Use complementary colors

4. IMPROVED TYPOGRAPHY:
   - Better font sizing hierarchy
   - Add subtle text shadows for depth
   - Better spacing and alignment

5. VISUAL POLISH:
   - Rounded corners with smoother radius
   - Better arrow design (maybe curved arrows)
   - Add subtle glow effects
   - Professional border styling

6. LAYOUT IMPROVEMENTS:
   - Better spacing
   - Aligned elements
   - Visual balance

IMPORTANT:
- Keep ALL Japanese text exactly the same
- Keep the same structure (2 columns, same content)
- Make it look like a premium business presentation
- Output ONLY the complete SVG code, nothing else
- Start with <?xml version="1.0" encoding="UTF-8"?>
"""

    print("\nAsking Gemini to create improved SVG...")
    print("This may take a moment...\n")

    response = model.generate_content(prompt)
    improved_svg = response.text

    # Clean up the response to extract just SVG
    if '```' in improved_svg:
        # Extract code from markdown code block
        parts = improved_svg.split('```')
        for part in parts:
            if '<?xml' in part or '<svg' in part:
                improved_svg = part.replace('xml', '').replace('svg', '').strip()
                break

    # Ensure it starts with XML declaration
    if not improved_svg.startswith('<?xml'):
        if '<svg' in improved_svg:
            start_idx = improved_svg.index('<svg')
            improved_svg = '<?xml version="1.0" encoding="UTF-8"?>\n' + improved_svg[start_idx:]

    # Save improved version
    output_path = Path(__file__).parent / "pbr_task_relationship_improved.svg"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(improved_svg)

    print("=" * 60)
    print(f"SUCCESS! Improved SVG saved to: {output_path.name}")
    print("=" * 60)
    print("\nKey improvements made by Gemini:")
    print("- Added gradients for depth and visual appeal")
    print("- Implemented drop shadows for 3D effect")
    print("- Enhanced color scheme for better contrast")
    print("- Improved typography hierarchy")
    print("- Added visual polish and professional touches")
    print("\nCompare the files:")
    print(f"  Original:  {svg_path.name}")
    print(f"  Improved:  {output_path.name}")
    print("\nOpen them in your browser to see the difference!")

if __name__ == "__main__":
    improve_svg_with_gemini()
