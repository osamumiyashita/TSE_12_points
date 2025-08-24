# 指示の設定
# Configuring instructions

**高品質な指示は、LLMベースのアプリにとって不可欠ですが、エージェントにとっては特に重要です。明確な指示は曖昧さを減らし、エージェントの意思決定を改善し、ワークフロー実行をよりスムーズにし、エラーを減らします。**

High-quality instructions are essential for any LLM-powered app, but especially critical for agents. Clear instructions reduce ambiguity and improve agent decision-making, resulting in smoother workflow execution and fewer errors.

## エージェント指示のベストプラクティス
## Best practices for agent instructions

| **既存文書の使用** | **ルーチンを作成する際は、既存の操作手順、サポートスクリプト、またはポリシー文書を使用してLLMフレンドリーなルーチンを作成します。例えば、カスタマーサービスでは、ルーチンは知識ベースの個別記事にほぼマップできます。** |
|-------------------|--------------------------------------------------------------------------------------------------------|
| **Use existing documents** | **When creating routines, use existing operating procedures, support scripts, or policy documents to create LLM-friendly routines. In customer service for example, routines can roughly map to individual articles in your knowledge base.** |

| **エージェントにタスクの分解を促す** | **密度の高いリソースから、より小さく明確なステップを提供することで、曖昧さを最小限に抑え、モデルが指示により良く従うことを支援します。** |
|-------------------------------------|------------------------------------------------------------------------------------------|
| **Prompt agents to break down tasks** | **Providing smaller, clearer steps from dense resources helps minimize ambiguity and helps the model better follow instructions.** |

| **明確なアクションの定義** | **ルーチンのすべてのステップが特定のアクションまたは出力に対応することを確認します。例えば、ステップは、エージェントにユーザーの注文番号を尋ねるか、アカウント詳細を取得するためにAPIを呼び出すよう指示する場合があります。アクション（およびユーザー向けメッセージの文言まで）について明示的にすることで、解釈のエラーの余地を少なくします。** |
|---------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Define clear actions** | **Make sure every step in your routine corresponds to a specific action or output. For example, a step might instruct the agent to ask the user for their order number or to call an API to retrieve account details. Being explicit about the action (and even the wording of a user-facing message) leaves less room for errors in interpretation.** |

| **エッジケースの把握** | **現実世界の相互作用はしばしば、ユーザーが不完全な情報を提供したり、予期しない質問をしたりする場合にどのように進めるかなどの決定ポイントを作成します。堅牢なルーチンは、一般的なバリエーションを予測し、必要な情報が欠けている場合の代替ステップなど、条件付きステップまたは分岐でそれらを処理する方法についての指示を含みます。** |
|----------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Capture edge cases** | **Real-world interactions often create decision points such as how to proceed when a user provides incomplete information or asks an unexpected question. A robust routine anticipates common variations and includes instructions on how to handle them with conditional steps or branches such as an alternative step if a required piece of info is missing.** |

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>11</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>