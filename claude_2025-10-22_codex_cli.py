#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Codex CLI - Code generation using OpenAI Codex models
Usage: python claude_2025-10-22_codex_cli.py "Create a function to sort a list"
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

def generate_code(prompt: str, language: str = "python", model: str = "gpt-4", temperature: float = 0.3):
    """Generate code using OpenAI's models (Codex-style)"""

    # Initialize OpenAI client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[ERROR] OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env file:")
        print("OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)

    client = OpenAI(api_key=api_key)

    # Create system prompt for code generation
    system_prompt = f"""You are an expert {language} programmer.
Generate clean, well-documented, production-ready code.
Include comments explaining the code.
Follow best practices and design patterns."""

    user_prompt = f"Write {language} code to: {prompt}"

    try:
        print(f"[Codex] Generating {language} code with {model}...\n")

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=2000
        )

        code = response.choices[0].message.content

        print("=" * 70)
        print(f"Generated {language.upper()} Code:")
        print("=" * 70)
        print(code)
        print("=" * 70)
        print(f"\n[INFO] Model: {model}")
        print(f"[INFO] Tokens used: {response.usage.total_tokens}")

        return code

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        sys.exit(1)


def main():
    """Main CLI entry point"""

    if len(sys.argv) < 2:
        print("Codex CLI - Code Generation Interface")
        print("\nUsage:")
        print('  python claude_2025-10-22_codex_cli.py "What to create"')
        print("\nOptions:")
        print('  --language python|javascript|java|cpp|rust|go')
        print('  --model gpt-4|gpt-4-turbo|gpt-3.5-turbo')
        print("\nExamples:")
        print('  python claude_2025-10-22_codex_cli.py "Create a binary search function"')
        print('  python claude_2025-10-22_codex_cli.py "REST API with FastAPI" --language python')
        print('  python claude_2025-10-22_codex_cli.py "React component for login" --language javascript')
        sys.exit(0)

    # Parse arguments
    prompt = sys.argv[1]
    language = "python"
    model = "gpt-4"

    # Check for language flag
    if "--language" in sys.argv:
        lang_index = sys.argv.index("--language")
        if len(sys.argv) > lang_index + 1:
            language = sys.argv[lang_index + 1]

    # Check for model flag
    if "--model" in sys.argv:
        model_index = sys.argv.index("--model")
        if len(sys.argv) > model_index + 1:
            model = sys.argv[model_index + 1]

    # Generate code
    generate_code(prompt, language=language, model=model)


if __name__ == "__main__":
    main()
