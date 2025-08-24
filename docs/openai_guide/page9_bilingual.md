# ツールの定義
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
</div>