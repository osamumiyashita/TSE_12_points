# エージェント設計の基礎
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
</div>