**Agents SDKは、ガードレールをファーストクラスの概念として扱い、デフォルトで楽観的実行に依存しています。このアプローチでは、プライマリエージェントがプロアクティブに出力を生成する一方で、ガードレールが同時に実行され、制約が違反された場合に例外をトリガーします。**

The Agents SDK treats guardrails as first-class concepts, relying on optimistic execution by default. Under this approach, the primary agent proactively generates outputs while guardrails run concurrently, triggering exceptions if constraints are breached.

**ガードレールは、ジェイルブレイク防止、関連性検証、キーワードフィルタリング、ブロックリスト強制、安全性分類などのポリシーを強制する関数またはエージェントとして実装できます。例えば、上記のエージェントは、`math_homework_tripwire`ガードレールが違反を特定して例外を発生させるまで、数学の質問入力を楽観的に処理します。**

Guardrails can be implemented as functions or agents that enforce policies such as jailbreak prevention, relevance validation, keyword filtering, blocklist enforcement, or safety classification. For example, the agent above processes a math question input optimistically until the math_homework_tripwire guardrail identifies a violation and raises an exception.

## 人間の介入を計画する
## Plan for human intervention

**人間の介入は、ユーザーエクスペリエンスを損なうことなく、エージェントの実世界でのパフォーマンスを向上させることを可能にする重要なセーフガードです。これは特に展開の初期段階で重要であり、失敗の特定、エッジケースの発見、堅牢な評価サイクルの確立に役立ちます。**

Human intervention is a critical safeguard enabling you to improve an agent's real-world performance without compromising user experience. It's especially important early in deployment, helping identify failures, uncover edge cases, and establish a robust evaluation cycle.

**人間の介入メカニズムを実装することで、エージェントがタスクを完了できない場合に優雅に制御を転送できます。カスタマーサービスでは、これは人間のエージェントに問題をエスカレートすることを意味します。コーディングエージェントの場合、これはユーザーに制御を戻すことを意味します。**

Implementing a human intervention mechanism allows the agent to gracefully transfer control when it can't complete a task. In customer service, this means escalating the issue to a human agent. For a coding agent, this means handing control back to the user.

**通常、人間の介入を正当化する2つの主要なトリガーがあります：**

Two primary triggers typically warrant human intervention:

**失敗しきい値の超過：** エージェントの再試行やアクションに制限を設定します。エージェントがこれらの制限を超えた場合（例：複数回の試行後に顧客の意図を理解できない）、人間の介入にエスカレートします。

**Exceeding failure thresholds:** Set limits on agent retries or actions. If the agent exceeds these limits (e.g., fails to understand customer intent after multiple attempts), escalate to human intervention.

**高リスクアクション：** 敏感、不可逆、または高い賭けを持つアクションは、エージェントの信頼性への自信が高まるまで人間の監視をトリガーすべきです。例には、ユーザーの注文のキャンセル、大規模な返金の承認、または支払いの実行が含まれます。

**High-risk actions:** Actions that are sensitive, irreversible, or have high stakes should trigger human oversight until confidence in the agent's reliability grows. Examples include canceling user orders, authorizing large refunds, or making payments.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>31</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

# 結論
# Conclusion

**エージェントは、ワークフロー自動化の新しい時代を示しており、システムが曖昧さを通じて推論し、ツール間でアクションを取り、高度な自律性で多段階のタスクを処理できます。より単純なLLMアプリケーションとは異なり、エージェントはワークフローをエンドツーエンドで実行し、複雑な決定、非構造化データ、または脆弱なルールベースシステムを含むユースケースに適しています。**

Agents mark a new era in workflow automation, where systems can reason through ambiguity, take action across tools, and handle multi-step tasks with a high degree of autonomy. Unlike simpler LLM applications, agents execute workflows end-to-end, making them well-suited for use cases that involve complex decisions, unstructured data, or brittle rule-based systems.

**信頼性の高いエージェントを構築するには、強固な基盤から始めます：有能なモデルを明確に定義されたツールと明確で構造化された指示と組み合わせます。複雑性レベルに合致するオーケストレーションパターンを使用し、単一のエージェントから始めて、必要な場合にのみマルチエージェントシステムに進化させます。ガードレールは、入力フィルタリング、ツール使用から人間による介入まで、あらゆる段階で重要であり、エージェントが本番環境で安全かつ予測可能に動作することを保証します。**

To build reliable agents, start with strong foundations: pair capable models with well-defined tools and clear, structured instructions. Use orchestration patterns that match your complexity level, starting with a single agent and evolving to multi-agent systems only when needed. Guardrails are critical at every stage, from input filtering and tool use to human-in-the-loop intervention, helping ensure agents operate safely and predictably in production.

**成功への展開への道はオール・オア・ナッシングではありません。小さく始め、実際のユーザーで検証し、時間をかけて能力を成長させます。適切な基盤と反復的なアプローチにより、エージェントは実際のビジネス価値を提供できます—タスクだけでなく、知能と適応性を持つワークフロー全体を自動化します。**

The path to successful deployment isn't all-or-nothing. Start small, validate with real users, and grow capabilities over time. With the right foundations and an iterative approach, agents can deliver real business value—automating not just tasks, but entire workflows with intelligence and adaptability.

**組織のためにエージェントを探索している場合、または最初の展開の準備をしている場合は、お気軽にお問い合わせください。私たちのチームは、あなたの成功を確実にするための専門知識、ガイダンス、実践的なサポートを提供できます。**

If you're exploring agents for your organization or preparing for your first deployment, feel free to reach out. Our team can provide the expertise, guidance, and hands-on support to ensure your success.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>32</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

# その他のリソース
# More resources

**APIプラットフォーム**  
API Platform

**ビジネス向けOpenAI**  
OpenAI for Business

**OpenAIストーリー**  
OpenAI Stories

**ChatGPT Enterprise**  
ChatGPT Enterprise

**OpenAIと安全性**  
OpenAI and Safety

**開発者ドキュメント**  
Developer Docs

**OpenAIはAI研究および展開企業です。私たちの使命は、汎用人工知能が全人類に利益をもたらすことを確実にすることです。**

OpenAI is an AI research and deployment company. Our mission is to ensure that artificial general intelligence benefits all of humanity.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>33</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>