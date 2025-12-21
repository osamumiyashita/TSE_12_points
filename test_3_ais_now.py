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
apis_ready = []

if os.getenv("ANTHROPIC_API_KEY"):
    print("✓ Claude API key found")
    apis_ready.append("claude")
else:
    print("✗ Claude API key missing")

if os.getenv("GOOGLE_API_KEY"):
    print("✓ Gemini API key found")
    apis_ready.append("gemini")
else:
    print("✗ Gemini API key missing")

if os.getenv("OPENAI_API_KEY"):
    print("✓ ChatGPT API key found")
    apis_ready.append("chatgpt")
else:
    print("✗ ChatGPT API key missing")

print(f"\nFound {len(apis_ready)} API keys: {', '.join(apis_ready)}")

# Test each AI
async def test_all():
    from mcp_multi_ai_server import MultiAICoordinator
    
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    print("\n" + "=" * 50)
    print("TESTING EACH AI")
    print("=" * 50)
    
    # Test Claude (you already have this working)
    if "claude" in apis_ready:
        try:
            print("\n1. Testing Claude...")
            result = await coordinator.delegate_task({
                "type": "general",
                "prompt": "Say 'Hello from Claude' in 5 words or less",
                "context": {}
            }, preferred_ai="claude")
            print(f"   Claude says: {result['response'][:100]}")
            print("   ✓ Claude is working!")
        except Exception as e:
            print(f"   ✗ Claude error: {str(e)[:50]}")
    
    # Test Gemini
    if "gemini" in apis_ready:
        try:
            print("\n2. Testing Gemini...")
            result = await coordinator.delegate_task({
                "type": "general",
                "prompt": "Say 'Hello from Gemini' in 5 words or less",
                "context": {}
            }, preferred_ai="gemini")
            print(f"   Gemini says: {result['response'][:100]}")
            print("   ✓ Gemini is working!")
        except Exception as e:
            print(f"   ✗ Gemini error: {str(e)[:50]}")
    
    # Test ChatGPT
    if "chatgpt" in apis_ready:
        try:
            print("\n3. Testing ChatGPT...")
            result = await coordinator.delegate_task({
                "type": "general",
                "prompt": "Say 'Hello from ChatGPT' in 5 words or less",
                "context": {}
            }, preferred_ai="openai")
            print(f"   ChatGPT says: {result['response'][:100]}")
            print("   ✓ ChatGPT is working!")
        except Exception as e:
            print(f"   ✗ ChatGPT error: {str(e)[:50]}")
    
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"\nYou can now use {len(apis_ready)} AIs!")
    print("\nTry this example:")
    print("  python examples_multi_ai_usage.py")

# Run the test
if __name__ == "__main__":
    asyncio.run(test_all())