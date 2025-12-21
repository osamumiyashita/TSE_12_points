#!/usr/bin/env python3
"""
Test GPT-5 Models with minimal parameters
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_gpt5_simple():
    """Test GPT-5 without optional parameters"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("Testing GPT-5 without max_tokens parameter")
    print("=" * 50)

    # Try GPT-5 without max_tokens
    model = "gpt-5"
    print(f"\nTesting model: {model}")
    print("-" * 30)

    try:
        # Minimal parameters - no max_tokens
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "What model are you?"}
            ]
        )

        result = response.choices[0].message.content
        print(f"[SUCCESS] {model} works!")
        print(f"Response: {result}")
        print(f"Model used: {response.model}")

    except Exception as e:
        error_str = str(e)
        print(f"[FAILED] Error details:")
        print(error_str[:500])

        # Try alternative endpoint or method if suggested in error
        if "v1/responses" in error_str:
            print("\nNote: GPT-5 might require a different endpoint (v1/responses)")

    # Also check model details
    print("\n" + "=" * 50)
    print("Checking GPT-5 model information...")

    try:
        model_info = client.models.retrieve("gpt-5")
        print(f"Model ID: {model_info.id}")
        print(f"Created: {model_info.created}")
        print(f"Owner: {model_info.owned_by}")
    except Exception as e:
        print(f"Could not retrieve GPT-5 model info: {e}")

if __name__ == "__main__":
    test_gpt5_simple()