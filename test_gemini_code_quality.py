#!/usr/bin/env python3
"""
Test Gemini 3 Pro code generation quality
Since Claude API has no credits, we'll test Gemini 3 vs ChatGPT
"""

import asyncio
import sys
from datetime import datetime
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

# Disable emoji/unicode to avoid Windows encoding issues
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

async def test_gemini_vs_chatgpt():
    """Compare Gemini 3 Pro vs ChatGPT on code generation"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    print("="*80)
    print("CODE GENERATION TEST: Gemini 3 Pro vs ChatGPT")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Test prompt
    prompt = """Write a Python function to calculate the Sharpe ratio for a portfolio.

Requirements:
- Accept portfolio returns (list or numpy array)
- Accept risk-free rate (default 0.02)
- Handle edge cases (empty data, zero volatility)
- Include type hints and docstring
- Return None if calculation is impossible

Formula: Sharpe Ratio = (Mean Portfolio Return - Risk-Free Rate) / Standard Deviation of Returns
"""

    print("Test Prompt:")
    print(prompt)
    print("\n" + "="*80 + "\n")

    # Test Gemini 3
    print("Testing GEMINI 3 PRO...")
    print("-"*80)
    try:
        gemini_result = await coordinator.delegate_task(
            {"prompt": prompt, "type": "code_generation"},
            preferred_ai="gemini"
        )
        print("\nGEMINI 3 PRO CODE:")
        print("-"*80)
        print(gemini_result['response'])
        print("-"*80)
        print(f"Length: {len(gemini_result['response'])} characters")
        gemini_success = True
    except Exception as e:
        print(f"Gemini 3 failed: {e}")
        gemini_success = False

    print("\n" + "="*80 + "\n")

    # Pause to respect rate limits
    await asyncio.sleep(3)

    # Test ChatGPT
    print("Testing CHATGPT (GPT-4)...")
    print("-"*80)
    try:
        chatgpt_result = await coordinator.delegate_task(
            {"prompt": prompt, "type": "code_generation"},
            preferred_ai="openai"
        )
        print("\nCHATGPT CODE:")
        print("-"*80)
        print(chatgpt_result['response'])
        print("-"*80)
        print(f"Length: {len(chatgpt_result['response'])} characters")
        chatgpt_success = True
    except Exception as e:
        print(f"ChatGPT failed: {e}")
        chatgpt_success = False

    print("\n" + "="*80)
    print("TEST COMPLETE")
    print("="*80)

    # Evaluation criteria
    print("\nEVALUATION CRITERIA:")
    print("1. Correctness - Is the Sharpe ratio formula implemented correctly?")
    print("2. Error Handling - Does it handle edge cases properly?")
    print("3. Type Hints - Are type hints included and correct?")
    print("4. Documentation - Is the docstring clear and complete?")
    print("5. Code Quality - Is the code clean, readable, maintainable?")
    print("6. Completeness - Does it meet all requirements?")

    print("\nRESULTS:")
    print(f"Gemini 3 Pro: {'SUCCESS' if gemini_success else 'FAILED'}")
    print(f"ChatGPT (GPT-4): {'SUCCESS' if chatgpt_success else 'FAILED'}")

    if gemini_success and chatgpt_success:
        print("\nBoth models generated code. Review the code above and evaluate:")
        print("- Which code would you trust in production?")
        print("- Which is more complete and correct?")
        print("- Which follows Python best practices better?")

async def test_gemini_only():
    """Test only Gemini 3 Pro code generation quality"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    print("="*80)
    print("GEMINI 3 PRO CODE GENERATION TEST")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Test cases
    tests = [
        {
            "name": "Financial Calculation",
            "prompt": "Write a Python function to calculate compound annual growth rate (CAGR) with error handling"
        },
        {
            "name": "Data Processing",
            "prompt": "Write a Python function that filters a list of dictionaries by multiple criteria using kwargs"
        },
        {
            "name": "Class Design",
            "prompt": "Create a Python class to represent a financial portfolio with methods to add positions and calculate total value"
        }
    ]

    for i, test in enumerate(tests, 1):
        print(f"\nTEST {i}: {test['name']}")
        print("-"*80)
        print(f"Prompt: {test['prompt']}")
        print()

        try:
            result = await coordinator.delegate_task(
                {"prompt": test['prompt'], "type": "code_generation"},
                preferred_ai="gemini"
            )
            print("GEMINI 3 CODE:")
            print(result['response'])
            print()
            print(f"AI Used: {result['ai_used']}")
            print(f"Length: {len(result['response'])} chars")
        except Exception as e:
            print(f"Error: {e}")

        print("\n" + "="*80)

        if i < len(tests):
            print("Waiting 3 seconds before next test...")
            await asyncio.sleep(3)

    print("\nALL TESTS COMPLETE")
    print("\nYour Assessment:")
    print("Based on the code above, how would you rate Gemini 3 Pro's code generation?")
    print("- Quality (1-10): ___")
    print("- Correctness (1-10): ___")
    print("- Completeness (1-10): ___")
    print("- Better than Claude for coding? (Yes/No): ___")

if __name__ == "__main__":
    print("\nSelect test mode:")
    print("1. Gemini 3 vs ChatGPT comparison")
    print("2. Gemini 3 quality test only (3 tests)")

    choice = input("\nEnter choice (1 or 2): ").strip()

    try:
        if choice == "1":
            asyncio.run(test_gemini_vs_chatgpt())
        elif choice == "2":
            asyncio.run(test_gemini_only())
        else:
            print("Invalid choice. Running Gemini vs ChatGPT...")
            asyncio.run(test_gemini_vs_chatgpt())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
