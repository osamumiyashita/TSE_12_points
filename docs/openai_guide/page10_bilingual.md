**例えば、Agents SDKを使用して上記で定義したエージェントに一連のツールを装備する方法は以下のとおりです：**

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
</div>