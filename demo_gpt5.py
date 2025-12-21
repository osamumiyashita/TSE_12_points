#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPT-5 Demo - Show that GPT-5 is working
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def demo_gpt5():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("GPT-5 DEMO")
    print("=" * 50)

    # Test GPT-5
    print("\nTesting GPT-5...")
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "user", "content": "What are your capabilities compared to GPT-4? Keep it brief."}
        ]
    )

    # Clean response for safe printing
    response_text = response.choices[0].message.content
    # Remove problematic Unicode characters
    response_clean = ''.join(char if ord(char) < 128 else ' ' for char in response_text)

    print(f"Model Used: {response.model}")
    print(f"Tokens Used: {response.usage.total_tokens}")
    print(f"\nResponse: {response_clean}")

    print("\n" + "=" * 50)
    print("SUCCESS: GPT-5 is working!")
    print("\nYou can now use GPT-5 in your project:")
    print('  model="gpt-5"      - Base GPT-5')
    print('  model="gpt-5.1"    - Latest GPT-5.1')
    print('  model="gpt-5-mini" - Fast & efficient')

if __name__ == "__main__":
    demo_gpt5()