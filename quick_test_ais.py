#!/usr/bin/env python3
"""Quick test to see if your 3 AIs are working!"""

import asyncio
import os
from dotenv import load_dotenv

# Load your API keys from .env
load_dotenv()

print("=" * 50)
print("TESTING YOUR 3 AI ASSISTANTS")
print("=" * 50)

# Check API keys
print("\nChecking API Keys:")

if os.getenv("GOOGLE_API_KEY"):
    print("[OK] Gemini API key found")
    
if os.getenv("OPENAI_API_KEY"):
    print("[OK] ChatGPT API key found")

print("\nTesting connections...")

# Quick test
async def quick_test():
    # Test Gemini
    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say hello in 3 words")
        print("\nGemini works! Response:", response.text[:50])
    except Exception as e:
        print(f"\nGemini error: {str(e)[:100]}")
    
    # Test ChatGPT
    try:
        import openai
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say hello in 3 words"}],
            max_tokens=20
        )
        print("ChatGPT works! Response:", response.choices[0].message.content)
    except Exception as e:
        print(f"ChatGPT error: {str(e)[:100]}")

# Run test
asyncio.run(quick_test())

print("\n" + "=" * 50)
print("TEST COMPLETE!")
print("If both work, you can now use Gemini and ChatGPT!")
print("=" * 50)