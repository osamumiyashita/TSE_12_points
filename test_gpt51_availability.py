"""
Test script to check GPT-5.1 model availability through OpenAI API
"""
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables
load_dotenv()

def test_gpt_model(model_name):
    """Test if a specific GPT model is available and working"""
    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        print(f"\n{'='*60}")
        print(f"Testing model: {model_name}")
        print(f"{'='*60}")

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What model are you? Please respond with just your model name."}
            ],
            max_tokens=50
        )

        result = response.choices[0].message.content
        print(f"[SUCCESS] Model {model_name} is available!")
        print(f"Response: {result}")
        print(f"Model used: {response.model}")
        return True

    except Exception as e:
        print(f"[FAILED] Model {model_name} is not available")
        print(f"Error: {str(e)}")
        return False

def main():
    """Test multiple GPT models"""

    # Check if API key exists
    if not os.getenv("OPENAI_API_KEY"):
        print("[ERROR] OPENAI_API_KEY not found in environment variables")
        print("Please set your OpenAI API key in .env file")
        return

    print("\n" + "="*60)
    print("OpenAI GPT Model Availability Test")
    print("="*60)

    # List of models to test
    models_to_test = [
        "gpt-4",              # Current model in use
        "gpt-5.1",           # GPT-5.1 base model
        "gpt-5.1-codex",     # GPT-5.1 Codex variant
        "gpt-5.1-codex-mini" # GPT-5.1 Codex mini variant
    ]

    results = {}
    for model in models_to_test:
        results[model] = test_gpt_model(model)

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    for model, available in results.items():
        status = "[OK] Available" if available else "[X] Not Available"
        print(f"{model:20s} : {status}")

    print(f"\n{'='*60}")
    if results.get("gpt-5.1") or results.get("gpt-5.1-codex"):
        print("[OK] GPT-5.1 models are available! You can update your MCP server.")
    else:
        print("[X] GPT-5.1 models are not yet available in your OpenAI account.")
        print("   Continue using gpt-4 for now.")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
