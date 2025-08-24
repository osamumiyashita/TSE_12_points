# モデルの選択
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
</div>