#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChatGPT CLI - Simple command-line interface for ChatGPT
Usage: python claude_2025-10-22_chatgpt_cli.py "Your question here"
"""

import sys
import os
from openai import OpenAI
from dotenv import load_dotenv

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Load environment variables
load_dotenv()

def chat(prompt: str, model: str = "gpt-4", temperature: float = 0.7, max_tokens: int = 2000):
    """Send a prompt to ChatGPT and get response"""

    # Initialize OpenAI client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[ERROR] OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env file:")
        print("OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)

    client = OpenAI(api_key=api_key)

    try:
        print(f"[ChatGPT] Using model: {model}...\n")

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )

        answer = response.choices[0].message.content

        print("=" * 70)
        print("ChatGPT Response:")
        print("=" * 70)
        print(answer)
        print("=" * 70)
        print(f"\n[INFO] Model: {model}")
        print(f"[INFO] Tokens used: {response.usage.total_tokens}")

        return answer

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        sys.exit(1)


def main():
    """Main CLI entry point"""

    if len(sys.argv) < 2:
        print("ChatGPT CLI - Simple interface for ChatGPT")
        print("\nUsage:")
        print('  python claude_2025-10-22_chatgpt_cli.py "Your question"')
        print("\nOptions:")
        print('  python claude_2025-10-22_chatgpt_cli.py "question" --model gpt-3.5-turbo')
        print('  python claude_2025-10-22_chatgpt_cli.py "question" --model gpt-4')
        print('  python claude_2025-10-22_chatgpt_cli.py "question" --model gpt-4-turbo')
        print("\nExamples:")
        print('  python claude_2025-10-22_chatgpt_cli.py "Explain quantum computing in simple terms"')
        print('  python claude_2025-10-22_chatgpt_cli.py "Write a Python function to reverse a string"')
        sys.exit(0)

    # Parse arguments
    prompt = sys.argv[1]
    model = "gpt-4"

    # Check for model flag
    if "--model" in sys.argv:
        model_index = sys.argv.index("--model")
        if len(sys.argv) > model_index + 1:
            model = sys.argv[model_index + 1]

    # Run the chat
    chat(prompt, model=model)


if __name__ == "__main__":
    main()
