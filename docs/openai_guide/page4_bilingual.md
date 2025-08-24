# エージェントとは何か？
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
</div>