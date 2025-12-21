#!/usr/bin/env python3
"""
GPT-5 Usage Examples - 最新のGPT-5モデルの使い方
"""

import os
import sys
import io
from dotenv import load_dotenv
from openai import OpenAI

# UTF-8エンコーディング設定
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

class GPT5Client:
    """GPT-5専用のクライアントクラス"""

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def chat_gpt5(self, message, model="gpt-5", system_prompt=None):
        """
        GPT-5で会話する
        注意: max_tokensパラメータはサポートされていません
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7  # temperatureは使用可能
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"

    def compare_models(self, prompt):
        """GPT-4とGPT-5の応答を比較"""

        models = ["gpt-4o", "gpt-5", "gpt-5.1"]
        results = {}

        for model in models:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}]
                )
                results[model] = {
                    "response": response.choices[0].message.content,
                    "model_used": response.model,
                    "tokens": response.usage.total_tokens if response.usage else "N/A"
                }
            except Exception as e:
                results[model] = {"error": str(e)[:100]}

        return results


# 使用例
def example_1_simple_chat():
    """例1: GPT-5での基本的なチャット"""
    print("=" * 60)
    print("例1: GPT-5での基本的なチャット")
    print("=" * 60)

    client = GPT5Client()

    response = client.chat_gpt5(
        "GPT-5の新機能について教えてください",
        model="gpt-5"
    )

    print("GPT-5の応答:")
    print(response)
    print()


def example_2_compare_models():
    """例2: モデル比較"""
    print("=" * 60)
    print("例2: GPT-4 vs GPT-5 比較")
    print("=" * 60)

    client = GPT5Client()

    prompt = "量子コンピューティングを一文で説明してください"
    results = client.compare_models(prompt)

    for model, result in results.items():
        print(f"\n{model}:")
        print("-" * 40)
        if "error" in result:
            print(f"Error: {result['error']}")
        else:
            print(f"応答: {result['response']}")
            print(f"使用モデル: {result['model_used']}")
            print(f"トークン数: {result['tokens']}")


def example_3_different_gpt5_models():
    """例3: 異なるGPT-5モデルの使用"""
    print("=" * 60)
    print("例3: 異なるGPT-5モデルの比較")
    print("=" * 60)

    client = GPT5Client()

    models = [
        ("gpt-5", "ベースモデル"),
        ("gpt-5-mini", "軽量・高速版"),
        ("gpt-5.1", "最新版")
    ]

    prompt = "AIの未来について一文で"

    for model_name, description in models:
        print(f"\n{model_name} ({description}):")
        print("-" * 40)

        response = client.chat_gpt5(prompt, model=model_name)
        print(response)


def example_4_advanced_usage():
    """例4: GPT-5の高度な使用例"""
    print("=" * 60)
    print("例4: GPT-5での複雑なタスク")
    print("=" * 60)

    client = GPT5Client()

    # 金融分析の例
    financial_prompt = """
    以下のデータから投資判断を行ってください：
    - 株価: 過去3年で50%上昇
    - P/E比率: 25
    - 売上成長率: 年15%
    - 業界平均P/E: 20

    簡潔に投資推奨を述べてください。
    """

    response = client.chat_gpt5(
        financial_prompt,
        model="gpt-5.1",
        system_prompt="あなたは経験豊富な金融アナリストです。"
    )

    print("GPT-5.1による金融分析:")
    print(response)


def main():
    """メイン実行関数"""

    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OpenAI APIキーが見つかりません")
        print(".envファイルにOPENAI_API_KEYを設定してください")
        return

    print("\n" + "=" * 70)
    print("GPT-5 使用例デモンストレーション")
    print("=" * 70 + "\n")

    try:
        example_1_simple_chat()
        example_2_compare_models()
        example_3_different_gpt5_models()
        example_4_advanced_usage()

        print("\n" + "=" * 70)
        print("重要な注意事項:")
        print("=" * 70)
        print("""
1. GPT-5では`max_tokens`パラメータはサポートされていません
2. レスポンスの長さはモデルが自動的に決定します
3. GPT-5.1が最新で最も高性能なバージョンです
4. GPT-5-miniは高速で低コストなオプションです

使用方法:
    from openai import OpenAI
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-5",  # または "gpt-5.1", "gpt-5-mini"
        messages=[{"role": "user", "content": "your prompt"}]
    )
""")

    except Exception as e:
        print(f"\nエラー: {e}")
        print("APIキーを確認してください")


if __name__ == "__main__":
    main()