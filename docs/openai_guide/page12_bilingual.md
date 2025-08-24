**o1やo3-miniなどの高度なモデルを使用して、既存文書から自動的に指示を生成できます。このアプローチを示すサンプルプロンプトは以下のとおりです：**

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
</div>