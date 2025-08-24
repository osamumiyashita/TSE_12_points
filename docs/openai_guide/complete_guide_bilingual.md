# エージェント構築実践ガイド
# A practical guide to building agents

---

**OpenAI**

---

*本ガイドは、大規模言語モデルの進歩により可能になった新しいカテゴリのLLMベースシステム「エージェント」の構築方法について、実践的で実用的なベストプラクティスを提供します。*

*This guide provides practical and actionable best practices for building "agents" - a new category of LLM-powered systems enabled by advances in large language models.*# 目次
# Contents

**エージェントとは何か？** | **What is an agent?** .......................................... 4

**いつエージェントを構築すべきか？** | **When should you build an agent?** ..................... 5

**エージェント設計の基礎** | **Agent design foundations** ................................. 7

**ガードレール** | **Guardrails** ........................................................ 24

**結論** | **Conclusion** .............................................................. 32

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>2</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | Practical guide to building agents
</div># はじめに
# Introduction

**大規模言語モデルは、複雑で多段階のタスクを処理する能力をますます向上させています。推論、マルチモーダル、ツール使用における進歩により、エージェントとして知られるLLMベースのシステムの新たなカテゴリが開放されました。**

Large language models are becoming increasingly capable of handling complex, multi-step tasks. Advances in reasoning, multimodality, and tool use have unlocked a new category of LLM-powered systems known as agents.

**本ガイドは、初めてのエージェント構築を検討するプロダクトチームとエンジニアリングチームを対象に設計されており、数多くの顧客展開から得られた洞察を実践的で実行可能なベストプラクティスに凝縮しています。有望なユースケースを特定するためのフレームワーク、エージェントロジックとオーケストレーションを設計するための明確なパターン、そしてエージェントが安全で予測可能かつ効果的に動作することを保証するベストプラクティスが含まれています。**

This guide is designed for product and engineering teams exploring how to build their first agents, distilling insights from numerous customer deployments into practical and actionable best practices. It includes frameworks for identifying promising use cases, clear patterns for designing agent logic and orchestration, and best practices to ensure your agents run safely, predictably, and effectively.

**本ガイドを読み終えれば、初めてのエージェント構築を自信を持って開始するために必要な基礎知識を身につけることができます。**

After reading this guide, you'll have the foundational knowledge you need to confidently start building your first agent.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>3</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># エージェントとは何か？
# What is an agent?

**従来のソフトウェアがユーザーによるワークフローの合理化と自動化を可能にする一方で、エージェントは高度な独立性をもってユーザーの代わりに同じワークフローを実行することができます。**

While conventional software enables users to streamline and automate workflows, agents are able to perform the same workflows on the users' behalf with a high degree of independence.

---

### エージェントとは、あなたの代わりに独立してタスクを達成するシステムです。
### Agents are systems that independently accomplish tasks on your behalf.

---

**ワークフローとは、ユーザーの目標を達成するために実行されなければならない一連のステップです。それが顧客サービス問題の解決であろうと、レストランの予約であろうと、コード変更のコミットであろうと、レポートの生成であろうと同様です。**

A workflow is a sequence of steps that must be executed to meet the user's goal, whether that's resolving a customer service issue, booking a restaurant reservation, committing a code change, or generating a report.

**LLMを統合しているが、ワークフロー実行の制御にそれらを使用していないアプリケーション—シンプルなチャットボット、単一ターンLLM、感情分類器などを考えてみてください—は、エージェントではありません。**

Applications that integrate LLMs but don't use them to control workflow execution—think simple chatbots, single-turn LLMs, or sentiment classifiers—are not agents.

**より具体的には、エージェントはユーザーの代わりに信頼性をもって一貫して行動することを可能にする中核的特徴を有しています：**

More concretely, an agent possesses core characteristics that allow it to act reliably and consistently on behalf of a user:

**01** &nbsp;&nbsp; **LLMを活用してワークフロー実行を管理し、意思決定を行います。ワークフローが完了したことを認識でき、必要に応じて積極的に行動を修正できます。失敗の場合には、実行を停止してユーザーに制御を戻すことができます。**

**01** &nbsp;&nbsp; It leverages an LLM to manage workflow execution and make decisions. It recognizes when a workflow is complete and can proactively correct its actions if needed. In case of failure, it can halt execution and transfer control back to the user.

**02** &nbsp;&nbsp; **外部システムと相互作用するための様々なツールにアクセスできます—コンテキストを収集し行動を取るために—そして明確に定義されたガードレールの範囲内で常に動作しながら、ワークフローの現在の状態に応じて動的に適切なツールを選択します。**

**02** &nbsp;&nbsp; It has access to various tools to interact with external systems—both to gather context and to take actions—and dynamically selects the appropriate tools depending on the workflow's current state, always operating within clearly defined guardrails.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>4</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># いつエージェントを構築すべきか？
# When should you build an agent?

**エージェントの構築には、システムが意思決定を行い複雑性を処理する方法について再考が必要です。従来の自動化とは異なり、エージェントは従来の決定論的およびルールベースのアプローチでは不十分なワークフローに独自に適しています。**

Building agents requires rethinking how your systems make decisions and handle complexity. Unlike conventional automation, agents are uniquely suited to workflows where traditional deterministic and rule-based approaches fall short.

**支払い詐欺分析の例を考えてみましょう。従来のルールエンジンはチェックリストのように機能し、事前設定された基準に基づいてトランザクションにフラグを立てます。対照的に、LLMエージェントは経験豊富な調査員のように機能し、コンテキストを評価し、微妙なパターンを考慮し、明確なルールが違反されていない場合でも疑わしい活動を特定します。この微妙な推論能力こそが、エージェントが複雑で曖昧な状況を効果的に管理することを可能にするものです。**

Consider the example of payment fraud analysis. A traditional rules engine works like a checklist, flagging transactions based on preset criteria. In contrast, an LLM agent functions more like a seasoned investigator, evaluating context, considering subtle patterns, and identifying suspicious activity even when clear-cut rules aren't violated. This nuanced reasoning capability is exactly what enables agents to manage complex, ambiguous situations effectively.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>5</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>**エージェントが価値を追加できる場所を評価する際は、特に従来の手法が摩擦に直面する場合において、これまで自動化に抵抗してきたワークフローを優先してください：**

As you evaluate where agents can add value, prioritize workflows that have previously resisted automation, especially where traditional methods encounter friction:

---

**01** &nbsp;&nbsp; **複雑な意思決定：** &nbsp;&nbsp; **微妙な判断、例外、またはコンテキストに敏感な決定を伴うワークフロー。例：顧客サービスワークフローにおける返金承認。**

**01** &nbsp;&nbsp; **Complex decision-making:** &nbsp;&nbsp; Workflows involving nuanced judgment, exceptions, or context-sensitive decisions, for example refund approval in customer service workflows.

---

**02** &nbsp;&nbsp; **維持が困難なルール：** &nbsp;&nbsp; **広範囲で複雑なルールセットのために扱いにくくなったシステム。更新が高コストまたはエラーが起こりやすい。例：ベンダーセキュリティレビューの実行。**

**02** &nbsp;&nbsp; **Difficult-to-maintain rules:** &nbsp;&nbsp; Systems that have become unwieldy due to extensive and intricate rulesets, making updates costly or error-prone, for example performing vendor security reviews.

---

**03** &nbsp;&nbsp; **非構造化データへの大きな依存：** &nbsp;&nbsp; **自然言語の解釈、ドキュメントからの意味抽出、またはユーザーとの会話的相互作用を伴うシナリオ。例：住宅保険請求の処理。**

**03** &nbsp;&nbsp; **Heavy reliance on unstructured data:** &nbsp;&nbsp; Scenarios that involve interpreting natural language, extracting meaning from documents, or interacting with users conversationally, for example processing a home insurance claim.

---

**エージェントの構築にコミットする前に、あなたのユースケースがこれらの基準を明確に満たすことを検証してください。そうでなければ、決定論的ソリューションで十分かもしれません。**

Before committing to building an agent, validate that your use case can meet these criteria clearly. Otherwise, a deterministic solution may suffice.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>6</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># エージェント設計の基礎
# Agent design foundations

**最も基本的な形において、エージェントは3つの核となるコンポーネントで構成されています：**

In its most fundamental form, an agent consists of three core components:

---

**01** &nbsp;&nbsp; **モデル** &nbsp;&nbsp; **エージェントの推論と意思決定を支えるLLM**

**01** &nbsp;&nbsp; **Model** &nbsp;&nbsp; The LLM powering the agent's reasoning and decision-making

---

**02** &nbsp;&nbsp; **ツール** &nbsp;&nbsp; **エージェントが行動を取るために使用できる外部関数またはAPI**

**02** &nbsp;&nbsp; **Tools** &nbsp;&nbsp; External functions or APIs the agent can use to take action

---

**03** &nbsp;&nbsp; **指示** &nbsp;&nbsp; **エージェントの動作を定義する明確なガイドラインとガードレール**

**03** &nbsp;&nbsp; **Instructions** &nbsp;&nbsp; Explicit guidelines and guardrails defining how the agent behaves

---

**OpenAIのAgents SDKを使用した場合、コードでは以下のような見た目になります。好みのライブラリを使用したり、ゼロから直接構築したりして同じ概念を実装することも可能です。**

Here's what this looks like in code when using OpenAI's Agents SDK. You can also implement the same concepts using your preferred library or building directly from scratch.

### Python

```python
1  weather_agent = Agent(
2      name="Weather agent",
3      instructions="You are a helpful agent who can talk to users about the 
4      weather.",
5      tools=[get_weather],
6  )
```

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>7</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># モデルの選択
# Selecting your models

**異なるモデルには、タスクの複雑性、レイテンシ、コストに関連する異なる強みとトレードオフがあります。次のセクションのオーケストレーションで見るように、ワークフロー内の異なるタスクに対して様々なモデルの使用を検討したい場合があります。**

Different models have different strengths and tradeoffs related to task complexity, latency, and cost. As we'll see in the next section on Orchestration, you might want to consider using a variety of models for different tasks in the workflow.

**すべてのタスクが最も賢いモデルを必要とするわけではありません—シンプルな検索や意図分類タスクは、より小さく高速なモデルで処理できる一方で、返金を承認するかどうかを決定するなどの困難なタスクは、より能力の高いモデルから恩恵を受ける可能性があります。**

Not every task requires the smartest model—a simple retrieval or intent classification task may be handled by a smaller, faster model, while harder tasks like deciding whether to approve a refund may benefit from a more capable model.

**うまく機能するアプローチは、パフォーマンスベースラインを確立するために、すべてのタスクに最も能力の高いモデルでエージェントのプロトタイプを構築することです。そこから、より小さなモデルに交換して、まだ許容可能な結果を達成するかどうかを確認してみてください。この方法により、エージェントの能力を早期に制限することなく、より小さなモデルが成功または失敗する箇所を診断できます。**

An approach that works well is to build your agent prototype with the most capable model for every task to establish a performance baseline. From there, try swapping in smaller models to see if they still achieve acceptable results. This way, you don't prematurely limit the agent's abilities, and you can diagnose where smaller models succeed or fail.

**要約すると、モデルを選択するための原則はシンプルです：**

In summary, the principles for choosing a model are simple:

**01** &nbsp;&nbsp; **パフォーマンスベースラインを確立するための評価を設定する**

**01** &nbsp;&nbsp; Set up evals to establish a performance baseline

**02** &nbsp;&nbsp; **利用可能な最高のモデルで精度目標を満たすことに焦点を当てる**

**02** &nbsp;&nbsp; Focus on meeting your accuracy target with the best models available

**03** &nbsp;&nbsp; **可能な場合、より大きなモデルをより小さなモデルに置き換えることで、コストとレイテンシを最適化する**

**03** &nbsp;&nbsp; Optimize for cost and latency by replacing larger models with smaller ones where possible

**OpenAIモデルの選択に関する包括的なガイドは、こちらで見つけることができます。**

You can find a comprehensive guide to selecting OpenAI models here.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>8</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># ツールの定義
# Defining tools

**ツールは、基盤となるアプリケーションやシステムからのAPIを使用することで、エージェントの能力を拡張します。APIのないレガシーシステムについては、エージェントはコンピューター使用モデルに依存して、人間がするのと同様に、WebとアプリケーションUIを通じてそれらのアプリケーションとシステムと直接相互作用できます。**

Tools extend your agent's capabilities by using APIs from underlying applications or systems. For legacy systems without APIs, agents can rely on computer-use models to interact directly with those applications and systems through web and application UIs—just as a human would.

**各ツールには標準化された定義が必要で、ツールとエージェント間の柔軟で多対多の関係を可能にします。十分に文書化され、徹底的にテストされ、再利用可能なツールは、発見可能性を向上させ、バージョン管理を簡素化し、冗長な定義を防ぎます。**

Each tool should have a standardized definition, enabling flexible, many-to-many relationships between tools and agents. Well-documented, thoroughly tested, and reusable tools improve discoverability, simplify version management, and prevent redundant definitions.

**大まかに言えば、エージェントは3種類のツールを必要とします：**

Broadly speaking, agents need three types of tools:

| **タイプ** | **説明** | **例** |
|------------|----------|--------|
| **データ** | エージェントがワークフローの実行に必要なコンテキストと情報を取得することを可能にします。 | トランザクションデータベースやCRMなどのシステムのクエリ、PDFドキュメントの読み取り、またはWebの検索。 |
| **アクション** | エージェントがデータベースへの新しい情報の追加、レコードの更新、メッセージの送信などのアクションを取るためにシステムと相互作用することを可能にします。 | メールとテキストの送信、CRMレコードの更新、顧客サービスチケットの人間への引き継ぎ。 |
| **オーケストレーション** | エージェント自体が他のエージェントのツールとして機能可能—オーケストレーションセクションのマネージャーパターンを参照。 | 返金エージェント、リサーチエージェント、ライティングエージェント。 |

| **Type** | **Description** | **Examples** |
|----------|-----------------|--------------|
| **Data** | Enable agents to retrieve context and information necessary for executing the workflow. | Query transaction databases or systems like CRMs, read PDF documents, or search the web. |
| **Action** | Enable agents to interact with systems to take actions such as adding new information to databases, updating records, or sending messages. | Send emails and texts, update a CRM record, hand-off a customer service ticket to a human. |
| **Orchestration** | Agents themselves can serve as tools for other agents—see the Manager Pattern in the Orchestration section. | Refund agent, Research agent, Writing agent. |

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>9</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>**例えば、Agents SDKを使用して上記で定義したエージェントに一連のツールを装備する方法は以下のとおりです：**

For example, here's how you would equip the agent defined above with a series of tools when using the Agents SDK:

### Python

```python
1   from agents import Agent, WebSearchTool, function_tool
2   
3   @function_tool
4   def save_results(output):
5       db.insert({"output": output, "timestamp": datetime.time()})
6       return "File saved"
7   
8   
9   search_agent = Agent(
10      name="Search agent",
11      instructions="Help the user search the internet and save results if 
12  asked.",
13      tools=[WebSearchTool(),save_results],
14  )
```

**必要なツール数が増加する場合は、複数のエージェント間でタスクを分割することを検討してください（オーケストレーションを参照）。**

As the number of required tools increases, consider splitting tasks across multiple agents (see Orchestration).

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>10</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># 指示の設定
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
</div>**o1やo3-miniなどの高度なモデルを使用して、既存文書から自動的に指示を生成できます。このアプローチを示すサンプルプロンプトは以下のとおりです：**

You can use advanced models, like o1 or o3-mini, to automatically generate instructions from existing documents. Here's a sample prompt illustrating this approach:

### Unset

```
1  "You are an expert in writing instructions for an LLM agent. Convert the 
   following help center document into a clear set of instructions, written in 
   a numbered list. The document will be a policy followed by an LLM. Ensure 
   that there is no ambiguity, and that the instructions are written as 
   directions for an agent. The help center document to convert is the 
   following {{help_center_doc}}"
```

**「あなたはLLMエージェント向けの指示作成の専門家です。以下のヘルプセンター文書を、番号付きリストで書かれた明確な指示セットに変換してください。この文書はLLMが従うべきポリシーとなります。曖昧さがないことを確認し、指示がエージェント向けの指示として書かれていることを確認してください。変換すべきヘルプセンター文書は以下のとおりです {{help_center_doc}}」**

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>12</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div># オーケストレーション
# Orchestration

**基礎的なコンポーネントが整ったところで、エージェントがワークフローを効果的に実行できるようにするオーケストレーションパターンを検討できます。**

With the foundational components in place, you can consider orchestration patterns to enable your agent to execute workflows effectively.

**複雑なアーキテクチャを持つ完全に自律的なエージェントをすぐに構築したくなりますが、顧客は通常、段階的なアプローチでより大きな成功を達成します。**

While it's tempting to immediately build a fully autonomous agent with complex architecture, customers typically achieve greater success with an incremental approach.

**一般的に、オーケストレーションパターンは2つのカテゴリに分類されます：**

In general, orchestration patterns fall into two categories:

**01** &nbsp;&nbsp; **単一エージェントシステム**。適切なツールと指示を装備した単一モデルがループでワークフローを実行します。

**01** &nbsp;&nbsp; **Single-agent systems**, where a single model equipped with appropriate tools and instructions executes workflows in a loop

**02** &nbsp;&nbsp; **マルチエージェントシステム**。ワークフロー実行が複数の協調エージェント間で分散されます。

**02** &nbsp;&nbsp; **Multi-agent systems**, where workflow execution is distributed across multiple coordinated agents

**各パターンを詳しく探ってみましょう。**

Let's explore each pattern in detail.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>13</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>