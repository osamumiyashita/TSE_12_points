#!/usr/bin/env python3
"""
SIMPLEST TEST FOR 3 AIs - Just run this!
No complex setup needed - this will tell you what's working
"""

import asyncio
import os
from pathlib import Path

print("=" * 60)
print("🤖 TESTING YOUR 3 AI ASSISTANTS")
print("=" * 60)

# Check for .env file
env_file = Path(".env")
if not env_file.exists():
    print("\n📝 Creating .env file for you...")
    with open(".env", "w") as f:
        f.write("# Add your API keys here:\n")
        f.write("ANTHROPIC_API_KEY=your_claude_key_here\n")
        f.write("GOOGLE_API_KEY=your_gemini_key_here\n")
        f.write("OPENAI_API_KEY=your_chatgpt_key_here\n")
    print("✅ Created .env file - Please add your API keys!")
    print("\nHow to get API keys:")
    print("1. Claude: https://console.anthropic.com/")
    print("2. Gemini: https://makersuite.google.com/app/apikey")
    print("3. ChatGPT: https://platform.openai.com/api-keys")
    exit()

# Try to load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("\n📦 Installing required packages...")
    import subprocess
    subprocess.run(["pip", "install", "python-dotenv"], check=True)
    from dotenv import load_dotenv
    load_dotenv()

# Check which APIs are configured
print("\n🔑 Checking API Keys:")
apis_ready = []

if os.getenv("ANTHROPIC_API_KEY") and os.getenv("ANTHROPIC_API_KEY") != "your_claude_key_here":
    print("✅ Claude API key found")
    apis_ready.append("claude")
else:
    print("❌ Claude API key missing - Add ANTHROPIC_API_KEY to .env")

if os.getenv("GOOGLE_API_KEY") and os.getenv("GOOGLE_API_KEY") != "your_gemini_key_here":
    print("✅ Gemini API key found")
    apis_ready.append("gemini")
else:
    print("❌ Gemini API key missing - Add GOOGLE_API_KEY to .env")

if os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_API_KEY") != "your_chatgpt_key_here":
    print("✅ ChatGPT API key found")
    apis_ready.append("openai")
else:
    print("❌ ChatGPT API key missing - Add OPENAI_API_KEY to .env")

if not apis_ready:
    print("\n⚠️ No API keys configured!")
    print("Please add at least one API key to the .env file")
    exit()

print(f"\n🚀 {len(apis_ready)} AI(s) ready to use: {', '.join(apis_ready)}")

# Now test the actual APIs
async def test_apis():
    print("\n" + "=" * 60)
    print("🧪 TESTING EACH AI")
    print("=" * 60)
    
    # Install required packages if needed
    packages_needed = []
    
    try:
        import anthropic
    except ImportError:
        packages_needed.append("anthropic")
    
    try:
        import google.generativeai
    except ImportError:
        packages_needed.append("google-generativeai")
    
    try:
        import openai
    except ImportError:
        packages_needed.append("openai")
    
    if packages_needed:
        print(f"\n📦 Installing: {', '.join(packages_needed)}")
        import subprocess
        subprocess.run(["pip", "install"] + packages_needed, check=True)
        print("✅ Packages installed!")
    
    # Now import and test
    results = {}
    
    # Test Claude
    if "claude" in apis_ready:
        print("\n🧑‍💻 Testing Claude...")
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            message = client.messages.create(
                model="claude-3-haiku-20240307",  # Using cheaper model for test
                max_tokens=50,
                messages=[{"role": "user", "content": "Say 'Hello from Claude' in 5 words or less"}]
            )
            results["claude"] = message.content[0].text
            print(f"✅ Claude works! Response: {results['claude']}")
        except Exception as e:
            print(f"❌ Claude error: {str(e)[:100]}")
            results["claude"] = None
    
    # Test Gemini
    if "gemini" in apis_ready:
        print("\n✍️ Testing Gemini...")
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content("Say 'Hello from Gemini' in 5 words or less")
            results["gemini"] = response.text
            print(f"✅ Gemini works! Response: {results['gemini']}")
        except Exception as e:
            print(f"❌ Gemini error: {str(e)[:100]}")
            results["gemini"] = None
    
    # Test ChatGPT
    if "openai" in apis_ready:
        print("\n🧮 Testing ChatGPT...")
        try:
            import openai
            client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",  # Using cheaper model for test
                messages=[{"role": "user", "content": "Say 'Hello from ChatGPT' in 5 words or less"}],
                max_tokens=50
            )
            results["openai"] = response.choices[0].message.content
            print(f"✅ ChatGPT works! Response: {results['openai']}")
        except Exception as e:
            print(f"❌ ChatGPT error: {str(e)[:100]}")
            results["openai"] = None
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    working = [ai for ai, result in results.items() if result]
    not_working = [ai for ai, result in results.items() if not result]
    
    if working:
        print(f"\n✅ Working AIs ({len(working)}):")
        for ai in working:
            print(f"   • {ai.upper()}: Ready to use!")
    
    if not_working:
        print(f"\n❌ Not Working ({len(not_working)}):")
        for ai in not_working:
            print(f"   • {ai.upper()}: Check API key and internet connection")
    
    if len(working) >= 2:
        print("\n🎉 Great! You can use multiple AIs together!")
        print("Try running: python examples_multi_ai_usage.py")
    elif len(working) == 1:
        print(f"\n👍 {working[0].upper()} is working! Add more API keys to use all three.")
    else:
        print("\n⚠️ No AIs working. Please check:")
        print("1. API keys are correct in .env file")
        print("2. Internet connection is active")
        print("3. API accounts have credits/quota")
    
    return results

# Run the test
if __name__ == "__main__":
    print("\n🔄 Starting tests...")
    results = asyncio.run(test_apis())
    
    print("\n" + "=" * 60)
    print("✨ TEST COMPLETE!")
    print("=" * 60)
    
    if any(results.values()):
        print("\n📝 Next Steps:")
        print("1. Run full examples: python examples_multi_ai_usage.py")
        print("2. Try collaborative mode: python mcp_multi_ai_server.py")
        print("3. Read the guide: HOW_TO_USE_THREE_AIS.md")
    
    print("\n👋 Happy coding with your AI team!")
    input("\nPress Enter to exit...")