#!/usr/bin/env python3
"""
Codex Alternative - Simple Version
OpenAI Codexの代替として、GPT-4/5を使用
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def codex_generate(prompt, model="gpt-4"):
    """
    Codexのようにコードを生成

    Args:
        prompt: 要求仕様
        model: 使用モデル（gpt-4, gpt-5など）
    """
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Codex風のシステムプロンプト
    system_prompt = """You are Codex, specialized in generating high-quality code.
Return clean, efficient code with proper error handling and documentation.
Focus on code quality and best practices."""

    # GPT-5はtemperatureパラメータを受け付けない
    if model.startswith("gpt-5"):
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
    else:
        # GPT-4などは低temperatureで正確なコード生成
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

    return response.choices[0].message.content

# 使用例
def main():
    print("CODEX ALTERNATIVE - Using GPT-4/5 for Code Generation")
    print("=" * 60)

    # 例1: GPT-4でコード生成（高速）
    print("\n1. GPT-4 Code Generation (Fast):")
    print("-" * 40)

    code = codex_generate(
        "Create a Python function to calculate RSI (Relative Strength Index)",
        model="gpt-4"
    )

    # ASCIIのみ表示
    code_clean = ''.join(c if ord(c) < 128 else '?' for c in code)
    print(code_clean[:400] + "...")

    # 例2: GPT-5でコード生成（高品質）
    print("\n2. GPT-5 Code Generation (High Quality):")
    print("-" * 40)

    try:
        code = codex_generate(
            "Create a function to validate and parse JSON with error handling",
            model="gpt-5"
        )

        code_clean = ''.join(c if ord(c) < 128 else '?' for c in code)
        print(code_clean[:400] + "...")

    except Exception as e:
        print(f"GPT-5 Error: {str(e)[:100]}")
        print("Using GPT-4 instead...")

    print("\n" + "=" * 60)
    print("SUMMARY: Codexの完璧な代替")
    print("=" * 60)
    print("""
旧Codex → 現在の推奨:

1. 高速コード生成: GPT-4 or GPT-4-turbo
2. 高品質コード: GPT-5 (利用可能な場合)
3. バランス型: GPT-4o

使い方:
code = codex_generate("Your requirements", model="gpt-4")
""")

if __name__ == "__main__":
    main()