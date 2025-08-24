# 単一エージェントシステム
# Single-agent systems

**単一エージェントは、ツールを段階的に追加することで多くのタスクを処理でき、複雑性を管理可能に保ち、評価とメンテナンスを簡素化します。各新しいツールは、時期尚早に複数のエージェントをオーケストレーションすることを強制することなく、その能力を拡張します。**

A single agent can handle many tasks by incrementally adding tools, keeping complexity manageable and simplifying evaluation and maintenance. Each new tool expands its capabilities without prematurely forcing you to orchestrate multiple agents.

```
Tools
Guardrails
Hooks
Instructions
Input → Agent → Output
```

**すべてのオーケストレーションアプローチには「実行」の概念が必要であり、通常は終了条件に到達するまでエージェントが動作できるようにするループとして実装されます。一般的な終了条件には、ツール呼び出し、特定の構造化出力、エラー、または最大ターン数への到達が含まれます。**

Every orchestration approach needs the concept of a 'run', typically implemented as a loop that lets agents operate until an exit condition is reached. Common exit conditions include tool calls, a certain structured output, errors, or reaching a maximum number of turns.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>14</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

**例えば、Agents SDKでは、エージェントは`Runner.run()`メソッドを使用して開始され、次のいずれかまでLLMをループします：**

For example, in the Agents SDK, agents are started using the `Runner.run()` method, which loops over the LLM until either:

**01** &nbsp;&nbsp; **特定の出力タイプで定義される最終出力ツールが呼び出される**

**01** &nbsp;&nbsp; A final-output tool is invoked, defined by a specific output type

**02** &nbsp;&nbsp; **モデルがツール呼び出しなしで応答を返す（例：直接的なユーザーメッセージ）**

**02** &nbsp;&nbsp; The model returns a response without any tool calls (e.g., a direct user message)

**使用例：**

Example usage:

### Python

```python
1  Agents.run(agent, [UserMessage("What's the capital of the USA?")])
```

**このwhileループの概念は、エージェントの機能の中心です。次に見るように、マルチエージェントシステムでは、ツール呼び出しとエージェント間のハンドオフのシーケンスを持つことができますが、終了条件が満たされるまでモデルが複数のステップを実行できるようにします。**

This concept of a while loop is central to the functioning of an agent. In multi-agent systems, as you'll see next, you can have a sequence of tool calls and handoffs between agents but allow the model to run multiple steps until an exit condition is met.

**マルチエージェントフレームワークへの切り替えなしに複雑性を管理するための効果的な戦略は、プロンプトテンプレートを使用することです。個別のユースケース用に多数の個別プロンプトを維持する代わりに、ポリシー変数を受け入れる単一の柔軟なベースプロンプトを使用します。このテンプレートアプローチは、様々なコンテキストに簡単に適応し、メンテナンスと評価を大幅に簡素化します。新しいユースケースが発生した場合、ワークフロー全体を書き直すのではなく、変数を更新できます。**

An effective strategy for managing complexity without switching to a multi-agent framework is to use prompt templates. Rather than maintaining numerous individual prompts for distinct use cases, use a single flexible base prompt that accepts policy variables. This template approach adapts easily to various contexts, significantly simplifying maintenance and evaluation. As new use cases arise, you can update variables rather than rewriting entire workflows.

### Unset

```
1  """ You are a call center agent. You are interacting with {{user_first_name}} who has been a member for {{user_tenure}}. The user's most common complains are about {{user_complaint_categories}}. Greet the user, thank them for being a loyal customer, and answer any questions the user may have!
```

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>15</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

# 複数のエージェントを作成することを検討すべき時
# When to consider creating multiple agents

**一般的な推奨事項は、まず単一エージェントの能力を最大化することです。より多くのエージェントは概念の直感的な分離を提供できますが、追加の複雑性とオーバーヘッドを導入する可能性があるため、多くの場合、ツールを持つ単一エージェントで十分です。**

Our general recommendation is to maximize a single agent's capabilities first. More agents can provide intuitive separation of concepts, but can introduce additional complexity and overhead, so often a single agent with tools is sufficient.

**多くの複雑なワークフローの場合、複数のエージェント間でプロンプトとツールを分割することで、パフォーマンスとスケーラビリティが向上します。エージェントが複雑な指示に従わなかったり、一貫して間違ったツールを選択したりする場合、システムをさらに分割し、より多くの個別のエージェントを導入する必要があるかもしれません。**

For many complex workflows, splitting up prompts and tools across multiple agents allows for improved performance and scalability. When your agents fail to follow complicated instructions or consistently select incorrect tools, you may need to further divide your system and introduce more distinct agents.

**エージェントを分割するための実用的なガイドラインには以下が含まれます：**

Practical guidelines for splitting agents include:

| **複雑なロジック** | **プロンプトに多くの条件文（複数のif-then-else分岐）が含まれ、プロンプトテンプレートのスケールが困難になる場合、各論理セグメントを別々のエージェントに分割することを検討してください。** |
|-------------------|--------------------------------------------------------------------------------------------------------|
| **Complex logic** | **When prompts contain many conditional statements (multiple if-then-else branches), and prompt templates get difficult to scale, consider dividing each logical segment across separate agents.** |

| **ツールの過負荷** | **問題は単にツールの数だけではなく、その類似性や重複です。いくつかの実装は、15以上の明確に定義された、個別のツールを成功裏に管理していますが、他のものは10未満の重複するツールで苦労しています。記述的な名前、明確なパラメータ、詳細な説明を提供することでツールの明確性を改善してもパフォーマンスが向上しない場合は、複数のエージェントを使用してください。** |
|-------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Tool overload** | **The issue isn't solely the number of tools, but their similarity or overlap. Some implementations successfully manage more than 15 well-defined, distinct tools while others struggle with fewer than 10 overlapping tools. Use multiple agents if improving tool clarity by providing descriptive names, clear parameters, and detailed descriptions doesn't improve performance.** |

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>16</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

# マルチエージェントシステム
# Multi-agent systems

**マルチエージェントシステムは、特定のワークフローと要件に応じて多数の方法で設計できますが、顧客との経験から、広く適用可能な2つのカテゴリが強調されています：**

While multi-agent systems can be designed in numerous ways for specific workflows and requirements, our experience with customers highlights two broadly applicable categories:

| **マネージャー（ツールとしてのエージェント）** | **中央の「マネージャー」エージェントが、ツール呼び出しを介して複数の専門エージェントを調整し、それぞれが特定のタスクまたはドメインを処理します。** |
|------------------------------------------------|------------------------------------------------------------------------------------------|
| **Manager (agents as tools)** | **A central "manager" agent coordinates multiple specialized agents via tool calls, each handling a specific task or domain.** |

| **分散型（エージェントからエージェントへのハンドオフ）** | **複数のエージェントがピアとして動作し、専門分野に基づいて互いにタスクをハンドオフします。** |
|--------------------------------------------------------|------------------------------------------------------------------------------------------|
| **Decentralized (agents handing off to agents)** | **Multiple agents operate as peers, handing off tasks to one another based on their specializations.** |

**マルチエージェントシステムは、エージェントがノードとして表されるグラフとしてモデル化できます。マネージャーパターンでは、エッジはツール呼び出しを表し、分散型パターンでは、エッジはエージェント間で実行を転送するハンドオフを表します。**

Multi-agent systems can be modeled as graphs, with agents represented as nodes. In the manager pattern, edges represent tool calls whereas in the decentralized pattern, edges represent handoffs that transfer execution between agents.

**オーケストレーションパターンに関係なく、同じ原則が適用されます：コンポーネントを柔軟で、組み合わせ可能で、明確で構造化されたプロンプトによって駆動されるように保ちます。**

Regardless of the orchestration pattern, the same principles apply: keep components flexible, composable, and driven by clear, well-structured prompts.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>17</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

# マネージャーパターン
# Manager pattern

**マネージャーパターンは、中央のLLM—「マネージャー」—がツール呼び出しを通じて専門エージェントのネットワークをシームレスにオーケストレーションすることを可能にします。コンテキストや制御を失う代わりに、マネージャーは適切なタイミングで適切なエージェントにタスクを知的に委任し、結果を結束力のある相互作用に楽に統合します。これにより、専門的な能力が常にオンデマンドで利用可能な、スムーズで統一されたユーザーエクスペリエンスが保証されます。**

The manager pattern empowers a central LLM—the "manager"—to orchestrate a network of specialized agents seamlessly through tool calls. Instead of losing context or control, the manager intelligently delegates tasks to the right agent at the right time, effortlessly synthesizing the results into a cohesive interaction. This ensures a smooth, unified user experience, with specialized capabilities always available on-demand.

**このパターンは、1つのエージェントのみがワークフロー実行を制御し、ユーザーへのアクセスを持つことを望むワークフローに理想的です。**

This pattern is ideal for workflows where you only want one agent to control workflow execution and have access to the user.

```
Translate 'hello' to 
Spanish, French and 
Italian for me!          →  Manager  → Task → Spanish agent
                                        Task → French agent
...                                     Task → Italian agent
```

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>18</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

**例えば、Agents SDKでこのパターンを実装する方法は以下のとおりです：**

For example, here's how you could implement this pattern in the Agents SDK:

### Python

```python
1   from agents import Agent, Runner
2   
3   
4   manager_agent = Agent(
5       name="manager_agent",
6       instructions=(
7           "You are a translation agent. You use the tools given to you to 
8           translate."
9           "If asked for multiple translations, you call the relevant tools."
10      ),
11      tools=[
12          spanish_agent.as_tool(
13              tool_name="translate_to_spanish",
14              tool_description="Translate the user's message to Spanish",
15          ),
16          french_agent.as_tool(
17              tool_name="translate_to_french",
18              tool_description="Translate the user's message to French",
19          ),
20          italian_agent.as_tool(
21              tool_name="translate_to_italian",
22              tool_description="Translate the user's message to Italian",
23          ),
```

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>19</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>

---

```python
24      ],
25  )
26  
27  
28  async def main():
29      msg = input("Translate 'hello' to Spanish, French and Italian for me!")
30  
31      orchestrator_output = await Runner.run(
32          manager_agent,msg)
33  
34      for message in orchestrator_output.new_messages:
35          print(f"Translation step: - {message.content}")
```

## 宣言的グラフと非宣言的グラフ
## Declarative vs non-declarative graphs

**一部のフレームワークは宣言的であり、開発者はワークフロー内のすべての分岐、ループ、条件を、ノード（エージェント）とエッジ（決定論的または動的ハンドオフ）で構成されるグラフを通じて事前に明示的に定義する必要があります。視覚的な明確性には有益ですが、このアプローチはワークフローがより動的で複雑になるにつれて、すぐに面倒で困難になる可能性があり、多くの場合、専門的なドメイン固有の言語を学ぶ必要があります。**

Some frameworks are declarative, requiring developers to explicitly define every branch, loop, and conditional in the workflow upfront through graphs consisting of nodes (agents) and edges (deterministic or dynamic handoffs). While beneficial for visual clarity, this approach can quickly become cumbersome and challenging as workflows grow more dynamic and complex, often necessitating the learning of specialized domain-specific languages.

**対照的に、Agents SDKはより柔軟でコードファーストのアプローチを採用しています。開発者は、グラフ全体を事前に定義する必要なく、馴染みのあるプログラミング構造を使用してワークフローロジックを直接表現でき、より動的で適応可能なエージェントオーケストレーションを可能にします。**

In contrast, the Agents SDK adopts a more flexible, code-first approach. Developers can directly express workflow logic using familiar programming constructs without needing to pre-define the entire graph upfront, enabling more dynamic and adaptable agent orchestration.

---

<div style="text-align: right; font-size: 14px; color: #666;">
<strong>20</strong> &nbsp;&nbsp;&nbsp;&nbsp; エージェント構築実践ガイド | A practical guide to building agents
</div>