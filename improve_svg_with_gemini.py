"""
Collaborate with Gemini to improve the PBR SVG visualization
"""
import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    from mcp_multi_ai_server import MultiAICoordinator
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("⚠️  MCP Multi-AI Server not found. Installing required packages...")
    print("Run: pip install anthropic google-generativeai openai")

async def improve_svg_with_gemini():
    """Use Gemini and Claude to analyze and improve the SVG"""

    if not MCP_AVAILABLE:
        print("❌ Please install required packages first!")
        return

    # Read current SVG
    svg_path = Path(__file__).parent / "pbr_task_relationship.svg"
    with open(svg_path, 'r', encoding='utf-8') as f:
        current_svg = f.read()

    print("🤖 Starting AI collaboration to improve SVG...")
    print("=" * 60)

    # Initialize coordinator
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    # Step 1: Have Gemini analyze the current SVG and suggest improvements
    print("\n📊 Step 1: Gemini analyzing current SVG design...")
    analysis_result = await coordinator.delegate_task({
        "type": "creative_writing",
        "prompt": f"""Analyze this SVG visualization about PBR (Price-to-Book Ratio) and tasks.

Current SVG code (first 500 chars):
{current_svg[:500]}

This is a Japanese business presentation slide. Please provide:
1. Visual design improvements (colors, layout, spacing, shadows, gradients)
2. Typography enhancements (better font weights, sizes, alignment)
3. Professional touches (subtle animations if needed, better visual hierarchy)
4. Accessibility improvements (better contrast, clearer visual flow)

Focus on making it more visually appealing and professional while keeping the Japanese text intact.""",
        "context": {}
    }, preferred_ai="gemini")

    print("\n✅ Gemini's Analysis:")
    print(analysis_result['response'])
    print("\n" + "=" * 60)

    # Step 2: Have Claude implement the improvements
    print("\n🔧 Step 2: Claude implementing SVG improvements...")
    improvement_result = await coordinator.delegate_task({
        "type": "code_generation",
        "prompt": f"""Based on these improvement suggestions from Gemini:

{analysis_result['response']}

And this current SVG:
{current_svg}

Create an improved, more visually appealing SVG with:
- Better color scheme with gradients
- Drop shadows for depth
- Improved typography hierarchy
- Better spacing and alignment
- Professional visual touches
- Smoother rounded corners where appropriate
- Better visual flow with improved arrows

Keep all Japanese text exactly the same. Output ONLY the complete SVG code.""",
        "context": {}
    }, preferred_ai="claude")

    print("\n✅ Claude has generated improved SVG!")

    # Extract SVG code from Claude's response
    improved_svg = improvement_result['response']

    # If response contains explanation before/after SVG, extract just the SVG
    if '<?xml' in improved_svg:
        start = improved_svg.index('<?xml')
        if '</svg>' in improved_svg:
            end = improved_svg.rindex('</svg>') + 6
            improved_svg = improved_svg[start:end]

    # Save improved version
    output_path = Path(__file__).parent / "pbr_task_relationship_improved.svg"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(improved_svg)

    print(f"\n💾 Saved improved SVG to: {output_path.name}")
    print("\n" + "=" * 60)

    # Step 3: Have Gemini review the final result
    print("\n🎨 Step 3: Gemini reviewing the final result...")
    review_result = await coordinator.delegate_task({
        "type": "creative_writing",
        "prompt": f"""Review this improved SVG and provide a brief summary of the visual enhancements made:

{improved_svg[:1000]}

List the key improvements in a concise, user-friendly way.""",
        "context": {}
    }, preferred_ai="gemini")

    print("\n✨ Gemini's Review of Improvements:")
    print(review_result['response'])
    print("\n" + "=" * 60)

    print("\n🎉 Done! Check both files:")
    print(f"   - Original: pbr_task_relationship.svg")
    print(f"   - Improved: pbr_task_relationship_improved.svg")
    print("\nOpen them in a browser to compare!")

if __name__ == "__main__":
    if not MCP_AVAILABLE:
        print("\n📦 Required packages not installed.")
        print("\nPlease run:")
        print("  pip install anthropic google-generativeai openai python-dotenv")
        print("\nThen set up your .env file with API keys.")
    else:
        asyncio.run(improve_svg_with_gemini())
