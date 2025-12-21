#!/usr/bin/env python3
"""
Test ChatGPT API Connection
Quick test to verify your OpenAI API key and connection work
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_connection():
    """Test the OpenAI API connection"""

    print("Testing ChatGPT API Connection...")
    print("-" * 40)

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[X] ERROR: OPENAI_API_KEY not found in environment variables")
        print("\nPlease add your API key to the .env file:")
        print("OPENAI_API_KEY=your_api_key_here")
        return False

    print(f"[OK] API Key found: {api_key[:7]}...{api_key[-4:]}")

    try:
        # Import OpenAI library
        from openai import OpenAI
        print("[OK] OpenAI library imported successfully")

        # Initialize client
        client = OpenAI(api_key=api_key)
        print("[OK] OpenAI client initialized")

        # Make a simple API call
        print("\nMaking test API call...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Using cheaper model for testing
            messages=[
                {"role": "user", "content": "Say 'Hello, the API is working!' in exactly 5 words."}
            ],
            max_tokens=20
        )

        # Get the response
        result = response.choices[0].message.content
        print(f"[OK] API Response: {result}")

        # Show available models
        print("\n" + "-" * 40)
        print("Connection successful! Available models:")
        print("- gpt-4: Most capable")
        print("- gpt-4-turbo: Faster, cost-effective")
        print("- gpt-3.5-turbo: Fast and economical")
        print("- gpt-4o: Optimized version")
        print("- gpt-4o-mini: Smaller, faster variant")

        return True

    except ImportError:
        print("[X] ERROR: OpenAI library not installed")
        print("\nInstall it with:")
        print("pip install openai")
        return False

    except Exception as e:
        print(f"[X] ERROR: {e}")
        print("\nPossible issues:")
        print("1. Invalid API key")
        print("2. No API credits remaining")
        print("3. Network connection issues")
        print("4. OpenAI service issues")
        return False


def show_usage_info():
    """Show how to use the ChatGPT API"""

    print("\n" + "=" * 60)
    print("QUICK USAGE GUIDE")
    print("=" * 60)

    print("""
To use ChatGPT in your code:

1. SIMPLE EXAMPLE:
   from openai import OpenAI
   client = OpenAI(api_key="your_key")

   response = client.chat.completions.create(
       model="gpt-4",
       messages=[{"role": "user", "content": "Hello!"}]
   )
   print(response.choices[0].message.content)

2. RUN EXAMPLES:
   python chatgpt_quick_start.py     # Simple examples
   python chatgpt_usage_example.py   # Advanced features

3. USE MCP SERVER:
   python mcp_chatgpt_server.py      # Start MCP server
   python mcp_multi_ai_server.py     # Multi-AI collaboration

4. AVAILABLE IN THIS PROJECT:
   - Direct OpenAI API usage
   - MCP server integration
   - Multi-AI collaboration (Claude + ChatGPT + Gemini)
""")


def main():
    """Main test function"""

    print("\n" + "=" * 60)
    print("ChatGPT API Connection Test")
    print("=" * 60 + "\n")

    if test_connection():
        print("\n[SUCCESS] ChatGPT API is ready to use!")
        show_usage_info()

        print("\n" + "=" * 60)
        print("Test completed successfully!")
        print("=" * 60)

        return 0
    else:
        print("\n[FAILED] Could not connect to ChatGPT API")
        print("\nPlease fix the issues above and try again.")

        return 1


if __name__ == "__main__":
    sys.exit(main())