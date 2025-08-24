# 🤖 Multi-AI MCP Server - Claude, Gemini & ChatGPT Working Together!

## 🎯 What This Does (Simple Explanation)

Imagine having **three super-smart assistants**:
- **Claude** 🧑‍💻 - The coding expert
- **Gemini** ✍️ - The creative writer
- **ChatGPT** 🧮 - The data analyst

This MCP server lets them **work together as a team** on your projects!

---

## 🚀 Quick Start (Easy Setup)

### Step 1: Install Requirements
```bash
pip install anthropic google-generativeai openai mcp
```

### Step 2: Set Your API Keys
Create a file called `.env`:
```
ANTHROPIC_API_KEY=your_claude_key_here
GOOGLE_API_KEY=your_gemini_key_here
OPENAI_API_KEY=your_chatgpt_key_here
```

### Step 3: Run the Server
```bash
python mcp_multi_ai_server.py
```

That's it! The AIs can now work together! 🎉

---

## 📚 How It Works (Like a Team)

### 🎭 Different Collaboration Modes:

1. **Sequential Mode** 📝
   - One AI starts, next AI continues, third AI finishes
   - Example: Research → Write → Review

2. **Parallel Mode** 🏃‍♂️🏃‍♀️🏃
   - All AIs work at the same time
   - Example: Get 3 different solutions to compare

3. **Specialized Mode** 🎯
   - Each AI does what it's best at
   - Claude codes, Gemini writes docs, ChatGPT analyzes data

4. **Consensus Mode** ✅
   - Multiple AIs check each other's work
   - Example: 3 AIs review code for bugs

---

## 🛠️ Available Tools

### 1. `query_ai` - Ask One AI
```python
# Ask Claude to write code
result = await session.call_tool("query_ai", {
    "ai": "claude",
    "prompt": "Write a Python function",
    "task_type": "code_generation"
})
```

### 2. `collaborative_analysis` - Team Work
```python
# Multiple AIs work on steps
result = await session.call_tool("collaborative_analysis", {
    "task": "Build a web app",
    "steps": [
        {"description": "Write the code", "ai": "claude"},
        {"description": "Create the docs", "ai": "gemini"},
        {"description": "Analyze performance", "ai": "openai"}
    ]
})
```

### 3. `compare_ai_responses` - Get Multiple Opinions
```python
# Ask all AIs the same question
result = await session.call_tool("compare_ai_responses", {
    "prompt": "Best way to optimize this?",
    "ais": ["claude", "gemini", "openai"]
})
```

### 4. `share_context` - Share Information
```python
# Set context all AIs can use
await session.call_tool("share_context", {
    "key": "project_goal",
    "value": "Build ranking system",
    "operation": "set"
})
```

---

## 💡 Real Examples for Your Project

### Example 1: Analyze Company Data
```python
# Three AIs analyze your ranking data
steps = [
    {"description": "Review ROIC calculations", "ai": "openai"},
    {"description": "Optimize the Python code", "ai": "claude"},
    {"description": "Write report for executives", "ai": "gemini"}
]
```

### Example 2: Fix Code Issues
```python
# Claude finds bugs, ChatGPT suggests fixes, Gemini documents changes
steps = [
    {"description": "Find bugs in code", "ai": "claude"},
    {"description": "Suggest mathematical corrections", "ai": "openai"},
    {"description": "Update documentation", "ai": "gemini"}
]
```

### Example 3: Create New Features
```python
# Build new feature with all AIs helping
steps = [
    {"description": "Design the algorithm", "ai": "openai"},
    {"description": "Implement in Python", "ai": "claude"},
    {"description": "Create user guide", "ai": "gemini"}
]
```

---

## 📊 Task Routing (Who Does What Best)

| Task Type | Best AI | Why |
|-----------|---------|-----|
| **Code Generation** | Claude | Expert at Python, debugging |
| **Code Review** | Claude | Finds bugs, suggests improvements |
| **Creative Writing** | Gemini | Best at documentation, reports |
| **Translation** | Gemini | Good with Japanese/English |
| **Data Analysis** | ChatGPT | Strong at math, statistics |
| **Math Problems** | ChatGPT | Accurate calculations |

---

## 🔧 Configuration

Edit `mcp_multi_ai_config.json` to customize:

```json
{
  "ai_preferences": {
    "task_routing": {
      "code_generation": "claude",
      "creative_writing": "gemini",
      "data_analysis": "openai"
    }
  }
}
```

---

## 🎮 Try It Now!

### Simple Test:
```bash
# Run the examples
python examples_multi_ai_usage.py
```

### In Your Code:
```python
import asyncio
from mcp import ClientSession

async def use_multi_ai():
    # Connect to server
    async with connect_to_mcp() as session:
        # Ask Claude for code
        code = await query_ai("claude", "Write function")
        
        # Ask Gemini for docs
        docs = await query_ai("gemini", "Document this")
        
        # Ask ChatGPT for analysis
        analysis = await query_ai("openai", "Analyze performance")
```

---

## 🚨 Troubleshooting

### Problem: "No API key"
**Solution:** Add keys to `.env` file

### Problem: "AI not responding"
**Solution:** Check internet connection, API limits

### Problem: "Wrong AI selected"
**Solution:** Specify AI explicitly: `"ai": "claude"`

---

## 📈 For Your Financial Project

This MCP server is perfect for:
- **EDINET data analysis** - ChatGPT analyzes, Claude processes, Gemini reports
- **Ranking calculations** - ChatGPT validates math, Claude optimizes code
- **Report generation** - Gemini writes, Claude formats, ChatGPT checks data
- **Bug fixing** - Claude finds bugs, ChatGPT suggests fixes, Gemini documents

---

## 🎯 Benefits

1. **3x Faster** - Three AIs working together
2. **Better Quality** - Each AI does what it's best at
3. **Automatic Fallback** - If one AI fails, others take over
4. **Easy Integration** - Works with your existing code

---

## 📝 Notes

- Each AI has its own strengths - use them wisely!
- You can use just one, two, or all three AIs
- Context is shared between all AIs automatically
- Works with your existing Claude Code setup

---

## 🆘 Need Help?

1. Check the examples: `python examples_multi_ai_usage.py`
2. Read the config: `mcp_multi_ai_config.json`
3. Run simple test: `python mcp_multi_ai_server.py`

---

**Ready to have three AI assistants working for you? Let's go! 🚀**