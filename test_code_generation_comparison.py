#!/usr/bin/env python3
"""
Test: Compare code generation quality between Claude and Gemini 3
Purpose: Validate the hypothesis that Gemini 3 might be better at code generation
"""

import asyncio
import json
from datetime import datetime
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

# Test cases for code generation
CODE_TESTS = [
    {
        "name": "Algorithm Implementation",
        "prompt": "Write a Python function to implement binary search on a sorted list. Include type hints, docstring, and handle edge cases.",
        "criteria": ["correctness", "efficiency", "documentation", "error_handling"]
    },
    {
        "name": "Data Processing",
        "prompt": "Write a Python function that takes a list of dictionaries representing financial data and calculates the compound annual growth rate (CAGR). Handle missing data gracefully.",
        "criteria": ["correctness", "edge_cases", "readability", "math_accuracy"]
    },
    {
        "name": "Class Design",
        "prompt": "Create a Python class for managing a company's financial metrics (revenue, profit, assets). Include methods to calculate ROE, ROIC, and debt-to-equity ratio.",
        "criteria": ["design", "encapsulation", "documentation", "correctness"]
    },
    {
        "name": "API Integration",
        "prompt": "Write a Python async function to fetch data from an API, handle rate limiting with exponential backoff, and retry on failure up to 3 times.",
        "criteria": ["async_handling", "error_handling", "retry_logic", "clean_code"]
    },
    {
        "name": "Data Validation",
        "prompt": "Write a Python function using Pydantic to validate XBRL financial data structure. Include validation for required fields, numeric ranges, and date formats.",
        "criteria": ["validation_logic", "type_safety", "error_messages", "completeness"]
    }
]

async def test_code_generation():
    """Compare Claude vs Gemini 3 on code generation tasks"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    print("="*80)
    print("CODE GENERATION COMPARISON: Claude vs Gemini 3 Pro")
    print("="*80)
    print(f"Test started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    results = []

    for i, test in enumerate(CODE_TESTS, 1):
        print(f"\n{'='*80}")
        print(f"TEST {i}/{len(CODE_TESTS)}: {test['name']}")
        print(f"{'='*80}")
        print(f"Prompt: {test['prompt'][:100]}...")
        print(f"Evaluation criteria: {', '.join(test['criteria'])}\n")

        test_result = {
            "test_name": test['name'],
            "prompt": test['prompt'],
            "criteria": test['criteria'],
            "responses": {}
        }

        # Test Claude
        print("⏳ Querying Claude...")
        try:
            claude_result = await coordinator.delegate_task(
                {
                    "prompt": test['prompt'],
                    "type": "code_generation"
                },
                preferred_ai="claude"
            )
            test_result["responses"]["claude"] = {
                "response": claude_result['response'],
                "length": len(claude_result['response']),
                "timestamp": datetime.now().isoformat()
            }
            print(f"✓ Claude response received ({len(claude_result['response'])} chars)")
            print(f"Preview:\n{claude_result['response'][:300]}...\n")
        except Exception as e:
            print(f"✗ Claude failed: {e}")
            test_result["responses"]["claude"] = {"error": str(e)}

        await asyncio.sleep(2)  # Rate limiting

        # Test Gemini 3
        print("⏳ Querying Gemini 3 Pro...")
        try:
            gemini_result = await coordinator.delegate_task(
                {
                    "prompt": test['prompt'],
                    "type": "general"  # Don't bias toward Claude
                },
                preferred_ai="gemini"
            )
            test_result["responses"]["gemini"] = {
                "response": gemini_result['response'],
                "length": len(gemini_result['response']),
                "timestamp": datetime.now().isoformat()
            }
            print(f"✓ Gemini 3 response received ({len(gemini_result['response'])} chars)")
            print(f"Preview:\n{gemini_result['response'][:300]}...\n")
        except Exception as e:
            print(f"✗ Gemini 3 failed: {e}")
            test_result["responses"]["gemini"] = {"error": str(e)}

        results.append(test_result)
        await asyncio.sleep(2)  # Rate limiting

    # Save detailed results
    output_file = f"code_generation_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*80}")
    print("COMPARISON COMPLETE")
    print(f"{'='*80}")
    print(f"Detailed results saved to: {output_file}")

    # Summary
    print("\n📊 SUMMARY:")
    print(f"Total tests: {len(CODE_TESTS)}")
    print(f"Claude responses: {sum(1 for r in results if 'error' not in r['responses'].get('claude', {}))}")
    print(f"Gemini 3 responses: {sum(1 for r in results if 'error' not in r['responses'].get('gemini', {}))}")

    print("\n📝 NEXT STEPS:")
    print("1. Review the detailed results in the JSON file")
    print("2. Manually evaluate code quality based on criteria")
    print("3. Test the generated code for correctness")
    print("4. Update MCP task routing if Gemini 3 performs better")

    print("\n💡 EVALUATION QUESTIONS:")
    print("- Which code is more correct and handles edge cases better?")
    print("- Which has better documentation and type hints?")
    print("- Which is more readable and maintainable?")
    print("- Which follows Python best practices more closely?")
    print("- Which would you prefer to use in production?")

async def quick_comparison():
    """Quick side-by-side comparison"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    prompt = "Write a Python function to calculate the Sharpe ratio for a portfolio. Include proper error handling and documentation."

    print("QUICK TEST: Calculate Sharpe Ratio")
    print("="*80)

    # Get both responses in parallel
    claude_task = coordinator.delegate_task(
        {"prompt": prompt, "type": "code_generation"},
        preferred_ai="claude"
    )
    gemini_task = coordinator.delegate_task(
        {"prompt": prompt, "type": "general"},
        preferred_ai="gemini"
    )

    claude_result, gemini_result = await asyncio.gather(claude_task, gemini_task)

    print("\n🔵 CLAUDE'S CODE:")
    print("-"*80)
    print(claude_result['response'])

    print("\n🟢 GEMINI 3's CODE:")
    print("-"*80)
    print(gemini_result['response'])

    print("\n" + "="*80)
    print("Which code do you prefer? Why?")

if __name__ == "__main__":
    import sys

    print("\nSelect test mode:")
    print("1. Full comparison (5 tests)")
    print("2. Quick comparison (1 test)")

    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        asyncio.run(test_code_generation())
    elif choice == "2":
        asyncio.run(quick_comparison())
    else:
        print("Invalid choice. Running quick comparison...")
        asyncio.run(quick_comparison())
