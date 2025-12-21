#!/usr/bin/env python3
"""
Test GPT-5 Models - Final Test with Proper Encoding
"""

import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Set UTF-8 encoding for output
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

def test_gpt5_models():
    """Test various GPT-5 models"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("GPT-5 Model Testing Report")
    print("=" * 60)

    # Models to test
    models_to_test = [
        ("gpt-5", "Base GPT-5 model"),
        ("gpt-5-mini", "Smaller, faster GPT-5"),
        ("gpt-5.1", "Updated GPT-5.1"),
        ("gpt-4o", "GPT-4o for comparison"),
    ]

    working_models = []
    failed_models = []

    for model_name, description in models_to_test:
        print(f"\nTesting: {model_name} - {description}")
        print("-" * 40)

        try:
            # Use minimal parameters
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant. Answer in one sentence."},
                    {"role": "user", "content": "What is your model name and version?"}
                ]
            )

            result = response.choices[0].message.content

            # Clean the response for safe printing
            result_clean = result.encode('ascii', 'ignore').decode('ascii')

            print(f"[SUCCESS] Response: {result_clean}")
            print(f"Model ID returned: {response.model}")
            print(f"Tokens used: {response.usage.total_tokens if response.usage else 'N/A'}")

            working_models.append({
                "name": model_name,
                "description": description,
                "model_id": response.model,
                "response": result_clean
            })

        except Exception as e:
            error_msg = str(e)[:200]
            print(f"[FAILED] Error: {error_msg}")
            failed_models.append({
                "name": model_name,
                "description": description,
                "error": error_msg
            })

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    if working_models:
        print("\nWORKING MODELS:")
        for model in working_models:
            print(f"  - {model['name']}: {model['description']}")
            print(f"    Model ID: {model['model_id']}")
    else:
        print("\nNo GPT-5 models are currently accessible.")

    if failed_models:
        print("\nFAILED MODELS:")
        for model in failed_models:
            print(f"  - {model['name']}: {model['description']}")

    # Recommendation
    print("\n" + "=" * 60)
    print("RECOMMENDATION")
    print("=" * 60)

    if any("gpt-5" in m['name'] for m in working_models):
        print("GPT-5 models are available! You can use them in your project.")
        print("\nTo use GPT-5 in your code:")
        print('client.chat.completions.create(model="gpt-5", messages=[...])')
    else:
        print("GPT-5 is not yet available for general use.")
        print("Recommended models for your project:")
        print("  - gpt-4o: Latest optimized GPT-4 (BEST)")
        print("  - gpt-4-turbo: Fast and cost-effective")
        print("  - gpt-4: Most capable standard model")

if __name__ == "__main__":
    test_gpt5_models()