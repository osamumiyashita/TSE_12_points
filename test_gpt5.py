#!/usr/bin/env python3
"""
Test GPT-5 Model Availability
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_gpt5():
    """Test if GPT-5 models are actually accessible"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # GPT-5 models from the list
    gpt5_models = [
        "gpt-5",
        "gpt-5-mini",
        "gpt-5-pro",
        "gpt-5.1",
        "chatgpt-4o-latest",  # Also test the latest ChatGPT model
        "gpt-4o"  # For comparison
    ]

    print("Testing GPT-5 Model Availability")
    print("=" * 50)

    for model in gpt5_models:
        print(f"\nTesting model: {model}")
        print("-" * 30)

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": "What model are you? Reply in one short sentence."}
                ],
                max_tokens=50
            )

            result = response.choices[0].message.content
            print(f"[SUCCESS] {model} works!")
            print(f"Response: {result}")

            # Show model details
            print(f"Model used: {response.model}")
            print(f"Usage: {response.usage.total_tokens} tokens")

        except Exception as e:
            print(f"[FAILED] {model} - Error: {str(e)[:100]}")

    print("\n" + "=" * 50)
    print("Test Complete!")

if __name__ == "__main__":
    test_gpt5()