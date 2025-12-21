#!/usr/bin/env python3
"""
Test Codex Models - コード生成特化モデルのテスト
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_codex_models():
    """Codex関連モデルをテスト"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("CODEX Model Testing")
    print("=" * 60)

    # テストするモデル
    models = [
        ("gpt-5-codex", "GPT-5 Codex版"),
        ("gpt-5.1-codex", "GPT-5.1 Codex版"),
        ("gpt-5.1-codex-mini", "GPT-5.1 Codex Mini版"),
        ("gpt-4", "GPT-4（比較用）"),
    ]

    # コード生成のテストプロンプト
    code_prompt = """
Write a Python function that:
1. Calculates the moving average of stock prices
2. Includes error handling
3. Has proper documentation
"""

    for model_name, description in models:
        print(f"\nTesting: {model_name} - {description}")
        print("-" * 40)

        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are an expert programmer. Return only code."},
                    {"role": "user", "content": code_prompt}
                ],
                temperature=0.2  # 低温度でより正確なコード生成
            )

            print("[SUCCESS] Model works!")
            print(f"Model ID: {response.model}")
            print(f"Response preview: {response.choices[0].message.content[:200]}...")

        except Exception as e:
            print(f"[FAILED] Error: {str(e)[:150]}")

    print("\n" + "=" * 60)
    print("RECOMMENDATION:")
    print("=" * 60)

def test_code_generation_comparison():
    """異なるモデルでのコード生成を比較"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    print("\n" + "=" * 60)
    print("Code Generation Comparison")
    print("=" * 60)

    # シンプルなコード生成タスク
    prompt = "Write a function to calculate P/E ratio with error handling"

    models_to_compare = [
        "gpt-4",
        "gpt-5",
        "gpt-5-codex"
    ]

    for model in models_to_compare:
        print(f"\n{model}:")
        print("-" * 40)

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # ASCIIのみを表示
            result = response.choices[0].message.content
            result_clean = ''.join(c if ord(c) < 128 else '?' for c in result)

            print(result_clean[:300])
            print(f"\nTokens: {response.usage.total_tokens if response.usage else 'N/A'}")

        except Exception as e:
            print(f"Error: {str(e)[:100]}")

def main():
    print("\n" + "=" * 70)
    print("CODEX & Code Generation Models Test")
    print("=" * 70 + "\n")

    test_codex_models()
    test_code_generation_comparison()

    print("\n" + "=" * 70)
    print("SUMMARY:")
    print("=" * 70)
    print("""
Codexの代替オプション:

1. GPT-4/GPT-5:
   - 汎用モデルだがコード生成も得意
   - system promptで「You are an expert programmer」を使用

2. GPT-5-codex (利用可能な場合):
   - コード生成に特化
   - より正確なシンタックス

3. 推奨設定:
   - temperature: 0.2-0.3（正確なコード生成）
   - system prompt: プログラミング専門家として設定
""")

if __name__ == "__main__":
    main()