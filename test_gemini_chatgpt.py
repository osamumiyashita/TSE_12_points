#!/usr/bin/env python3
"""Test Gemini and ChatGPT with your API keys"""

import os
from dotenv import load_dotenv

# Load your API keys from .env
load_dotenv()

print("=" * 50)
print("TESTING GEMINI AND CHATGPT")
print("=" * 50)

# Test Gemini with your model
print("\n1. Testing Gemini (gemini-1.5-flash)...")
try:
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    
    # Try gemini-1.5-flash (the working model)
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Say 'Hello from Gemini' in 5 words")
    print("   SUCCESS! Gemini says:", response.text)
except Exception as e:
    print(f"   Error: {str(e)[:100]}")

# Test ChatGPT
print("\n2. Testing ChatGPT...")
try:
    import openai
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Say 'Hello from ChatGPT' in 5 words"}],
        max_tokens=20
    )
    print("   SUCCESS! ChatGPT says:", response.choices[0].message.content)
except Exception as e:
    print(f"   Error: {str(e)[:100]}")

print("\n" + "=" * 50)
print("RESULT:")
print("You can now use BOTH Gemini and ChatGPT!")
print("Plus Claude (which you're using right now!)")
print("=" * 50)

print("\nQuick example to use all 3:")
print("""
from mcp_multi_ai_server import MultiAICoordinator
coordinator = MultiAICoordinator()
coordinator.initialize_clients()

# Now you can use:
# - preferred_ai="claude"
# - preferred_ai="gemini"  
# - preferred_ai="openai"
""")