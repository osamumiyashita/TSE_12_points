#!/usr/bin/env python3
"""
Codex Alternative - GPT-4/5をコード生成用に最適化
旧Codexと同等以上の性能を実現
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class CodexAlternative:
    """Codexの代替として最適化されたコード生成クラス"""

    def __init__(self, model="gpt-5"):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model

    def generate_code(self, prompt, language="python"):
        """
        Codexのようにコードを生成

        Args:
            prompt: コード生成の要求
            language: プログラミング言語
        """
        system_prompt = f"""You are Codex, an AI system specialized in generating high-quality {language} code.
Rules:
1. Return ONLY code, no explanations unless specifically asked
2. Include comprehensive error handling
3. Add clear documentation and type hints
4. Follow best practices and design patterns
5. Optimize for performance and readability"""

        # GPT-5はtemperatureをサポートしない
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }

        # GPT-5以外はtemperatureを設定
        if not self.model.startswith("gpt-5"):
            kwargs["temperature"] = 0.2

        response = self.client.chat.completions.create(**kwargs)

        return response.choices[0].message.content

    def review_code(self, code):
        """コードレビュー機能（Codex+）"""
        prompt = f"""Review this code like a senior developer:
1. Find bugs and security issues
2. Suggest performance optimizations
3. Improve code quality

Code:
{code}"""

        return self.generate_code(prompt)

    def fix_code(self, code, error_message):
        """エラーを自動修正（Codex+）"""
        prompt = f"""Fix this code that has the following error:
Error: {error_message}

Code:
{code}

Return the fixed code only."""

        return self.generate_code(prompt)

    def explain_code(self, code):
        """コードを説明（Codex+）"""
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Explain code clearly and concisely"},
                {"role": "user", "content": f"Explain this code:\n{code}"}
            ]
        }

        # GPT-5以外はtemperatureを設定
        if not self.model.startswith("gpt-5"):
            kwargs["temperature"] = 0.3

        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content


# 使用例
def demo():
    """Codex代替デモンストレーション"""

    print("=" * 60)
    print("CODEX ALTERNATIVE DEMO - GPT-5 Optimized for Code")
    print("=" * 60)

    codex = CodexAlternative(model="gpt-5")

    # 例1: 株価分析関数の生成
    print("\n1. Generate Stock Analysis Function:")
    print("-" * 40)

    code = codex.generate_code("""
Create a function that:
1. Fetches real-time stock data
2. Calculates technical indicators (RSI, MACD)
3. Returns buy/sell signals
Include error handling and type hints
""")

    # Clean output for display
    code_clean = ''.join(c if ord(c) < 128 else '?' for c in code)
    print(code_clean[:500] + "...")

    # 例2: コード修正
    print("\n2. Fix Broken Code:")
    print("-" * 40)

    broken_code = """
def calculate_pe_ratio(price, earnings):
    return price / earnings  # Division by zero error possible
"""

    fixed = codex.fix_code(
        broken_code,
        "ZeroDivisionError when earnings is 0"
    )

    fixed_clean = ''.join(c if ord(c) < 128 else '?' for c in fixed)
    print(fixed_clean[:300])

    # 例3: 高速版（GPT-4）
    print("\n3. Fast Code Generation (GPT-4):")
    print("-" * 40)

    codex_fast = CodexAlternative(model="gpt-4-turbo")
    fast_code = codex_fast.generate_code(
        "Create a function to validate email addresses"
    )

    fast_clean = ''.join(c if ord(c) < 128 else '?' for c in fast_code)
    print(fast_clean[:300])

    print("\n" + "=" * 60)
    print("CODEX ALTERNATIVE READY!")
    print("=" * 60)


def compare_models_for_code():
    """異なるモデルのコード生成能力を比較"""

    print("\n" + "=" * 60)
    print("Model Comparison for Code Generation")
    print("=" * 60)

    models = [
        ("gpt-4", "Fast, reliable"),
        ("gpt-4-turbo", "Faster, cost-effective"),
        ("gpt-5", "Most advanced"),
        ("gpt-5-mini", "Quick & efficient")
    ]

    prompt = "Write a binary search function with comments"

    for model_name, description in models:
        print(f"\n{model_name} - {description}:")
        print("-" * 40)

        try:
            codex = CodexAlternative(model=model_name)
            result = codex.generate_code(prompt)

            # Display first 200 chars
            result_clean = ''.join(c if ord(c) < 128 else '?' for c in result)
            print(result_clean[:200])

        except Exception as e:
            print(f"Error: {str(e)[:100]}")


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OpenAI API key not found")
        exit(1)

    demo()
    compare_models_for_code()

    print("\n" + "=" * 60)
    print("RECOMMENDATION:")
    print("=" * 60)
    print("""
Codexの完璧な代替:

1. GPT-5 + 専用プロンプト = 最高品質のコード
2. GPT-4-turbo = 高速で実用的
3. temperature=0.2 = 正確なコード生成

使い方:
from codex_alternative import CodexAlternative
codex = CodexAlternative(model="gpt-5")
code = codex.generate_code("Your requirements")
""")