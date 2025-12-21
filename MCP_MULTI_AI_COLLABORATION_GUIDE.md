# MCP Multi-AI Collaboration System
## Claude AI + Gemini + ChatGPT Working Together

**Created:** 2025-11-22
**Location:** `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking`

---

## 📋 Table of Contents

1. [What is MCP?](#what-is-mcp)
2. [System Architecture](#system-architecture)
3. [Current Setup](#current-setup)
4. [How It Works](#how-it-works)
5. [Setup & Configuration](#setup--configuration)
6. [Usage Examples](#usage-examples)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 What is MCP?

**MCP (Model Context Protocol)** is a protocol that enables AI models to communicate with each other and share context seamlessly. Think of it as a **universal translator** that allows different AI systems to work together as a team.

### Key Benefits

- **Specialized Tasks**: Each AI does what it's best at
- **Seamless Collaboration**: AIs can pass work between each other
- **Shared Context**: All AIs work with the same information
- **Fallback Support**: If one AI fails, others can take over
- **Parallel Processing**: Multiple AIs can work simultaneously

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Multi-AI Server                      │
│                  (mcp_multi_ai_server.py)                   │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│    Claude    │    │    Gemini    │    │   ChatGPT    │
│ (Anthropic)  │    │   (Google)   │    │   (OpenAI)   │
├──────────────┤    ├──────────────┤    ├──────────────┤
│   Best for:  │    │   Best for:  │    │   Best for:  │
│ • Code Gen   │    │ • Writing    │    │ • Data Anal. │
│ • Code Review│    │ • Translation│    │ • Math       │
│ • Debugging  │    │ • Docs       │    │ • Reasoning  │
└──────────────┘    └──────────────┘    └──────────────┘
```

### Component Overview

| Component | File | Purpose |
|-----------|------|---------|
| **MCP Server** | `mcp_multi_ai_server.py` | Core coordination server |
| **Coordinator** | `MultiAICoordinator` class | Routes tasks to appropriate AI |
| **Examples** | `examples_multi_ai_usage.py` | Usage demonstrations |
| **Simple Test** | `simple_3ai_test.py` | Quick functionality test |
| **Config** | `.env` | API keys and configuration |

---

## 📁 Current Setup

Your repository already has a complete MCP multi-AI system configured:

```
ranking/
├── mcp_multi_ai_server.py          # Main MCP server
├── examples_multi_ai_usage.py      # Usage examples
├── simple_3ai_test.py              # Quick test script
├── simple_demo_3_ais.py            # Demo script
├── .env                             # API keys (configured ✓)
├── MCP_MULTI_AI_README_PK.md       # Quick reference
├── QUICK_START_3_AIS_PK.md         # Quick start guide
└── HOW_TO_USE_THREE_AIS_PK.md      # Detailed usage guide
```

### API Keys Status

All three API keys are currently configured:
- ✅ **ANTHROPIC_API_KEY** - Claude AI
- ✅ **GOOGLE_API_KEY** - Gemini
- ✅ **OPENAI_API_KEY** - ChatGPT

---

## ⚙️ How It Works

### 1. Task Routing (Automatic AI Selection)

The system automatically routes tasks to the most appropriate AI:

```python
Task Type               →  Selected AI    →  Reason
────────────────────────────────────────────────────────
code_generation        →  Claude         →  Expert coder
code_review            →  Claude         →  Bug detection
debugging              →  Claude         →  Problem solving
creative_writing       →  Gemini         →  Best writer
translation            →  Gemini         →  Language skills
summarization          →  Gemini         →  Content synthesis
data_analysis          →  ChatGPT        →  Math & stats
math                   →  ChatGPT        →  Calculations
reasoning              →  ChatGPT        →  Logic problems
```

### 2. Collaboration Modes

#### A. Sequential Mode
AIs work one after another, each building on previous work:

```
Step 1: ChatGPT analyzes data
   ↓
Step 2: Claude writes code based on analysis
   ↓
Step 3: Gemini documents the solution
   ↓
Result: Complete solution with all perspectives
```

#### B. Parallel Mode
Multiple AIs work simultaneously on the same question:

```
           Same Question
                 │
     ┌───────────┼───────────┐
     ▼           ▼           ▼
  Claude      Gemini     ChatGPT
     │           │           │
     └───────────┴───────────┘
              │
         Compare Results
```

#### C. Specialized Mode
Each AI handles specific parts of the task:

```
Project: Build Web Scraper
├─ Claude:  Write the code
├─ ChatGPT: Design data structure
└─ Gemini:  Create documentation
```

### 3. Context Sharing

All AIs share context through the MCP server:

```python
# Set shared context
share_context(key="project_goal", value="EDINET analysis")

# All AIs can now access this context
Claude:   Uses context for code generation
Gemini:   Uses context for documentation
ChatGPT:  Uses context for data analysis
```

---

## 🚀 Setup & Configuration

### Prerequisites

1. **Python 3.8+** installed
2. **API Keys** from all three services
3. **Required packages** installed

### Installation

```bash
# Navigate to project directory
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

# Install dependencies (if not already installed)
pip install -r requirements_mcp.txt

# Or install individually:
pip install anthropic google-generativeai openai mcp python-dotenv
```

### API Key Setup

Your `.env` file should contain (already configured ✓):

```env
ANTHROPIC_API_KEY=sk-ant-xxxxx
GOOGLE_API_KEY=AIzaxxxxx
OPENAI_API_KEY=sk-xxxxx
```

### Verify Installation

```bash
# Quick verification
python simple_3ai_test.py

# Or check API keys
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Claude:', 'OK' if os.getenv('ANTHROPIC_API_KEY') else 'MISSING')"
```

---

## 💻 Usage Examples

### Example 1: Query Specific AI

```python
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def ask_claude():
    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    # Ask Claude to write code
    result = await coordinator.delegate_task(
        {
            "prompt": "Write a Python function to calculate compound interest",
            "type": "code_generation"
        },
        preferred_ai="claude"
    )

    print("Claude says:")
    print(result['response'])

asyncio.run(ask_claude())
```

### Example 2: Collaborative Analysis

```python
async def collaborative_project():
    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    # Multiple AIs work together
    result = await coordinator.collaborative_task(
        task_description="Analyze EDINET financial data",
        steps=[
            {
                "description": "Extract key financial metrics from raw data",
                "ai": "openai",
                "type": "data_analysis"
            },
            {
                "description": "Write Python code to process the metrics",
                "ai": "claude",
                "type": "code_generation"
            },
            {
                "description": "Create executive summary report",
                "ai": "gemini",
                "type": "creative_writing"
            }
        ]
    )

    # Each step builds on previous results
    for step in result['steps']:
        print(f"Step {step['step_number']}: {step['description']}")
        print(f"Handled by: {step['ai_used']}")
        print(f"Result: {step['result'][:200]}...\n")

asyncio.run(collaborative_project())
```

### Example 3: Compare Responses

```python
async def compare_ais():
    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    question = "What's the best way to optimize database queries?"

    # Get answers from all three AIs
    for ai in ["claude", "gemini", "openai"]:
        result = await coordinator.delegate_task(
            {"prompt": question, "type": "general"},
            preferred_ai=ai
        )
        print(f"\n{ai.upper()} says:")
        print(result['response'])

asyncio.run(compare_ais())
```

### Example 4: Auto-Selection

```python
async def auto_select():
    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    # System automatically picks the best AI
    tasks = [
        {"prompt": "Write a sorting algorithm", "type": "code_generation"},
        {"prompt": "Translate this to Japanese", "type": "translation"},
        {"prompt": "Calculate portfolio variance", "type": "math"}
    ]

    for task in tasks:
        result = await coordinator.delegate_task(task, preferred_ai="auto")
        print(f"Task type: {task['type']}")
        print(f"AI selected: {result['ai_used']}")
        print(f"Result: {result['response'][:200]}...\n")

asyncio.run(auto_select())
```

---

## 🎯 Best Practices

### 1. Task Assignment

**Do:**
- Let Claude handle code generation and review
- Use Gemini for documentation and creative content
- Assign data analysis and math to ChatGPT
- Use "auto" mode for general tasks

**Don't:**
- Force wrong AI for wrong task (e.g., Gemini for complex math)
- Ignore AI specializations
- Use all three AIs for simple tasks

### 2. Context Management

**Do:**
```python
# Share important context
await coordinator.share_context(
    key="project_requirements",
    value="Build ROIC ranking system for Japanese companies",
    operation="set"
)
```

**Don't:**
```python
# Don't repeatedly ask same question without context
# Each AI would give different answer without shared context
```

### 3. Collaborative Workflows

**Recommended Pattern:**
```python
steps = [
    # Step 1: Analysis (ChatGPT)
    {"description": "Analyze data requirements", "ai": "openai"},

    # Step 2: Implementation (Claude)
    {"description": "Write the code", "ai": "claude"},

    # Step 3: Documentation (Gemini)
    {"description": "Create user guide", "ai": "gemini"},

    # Step 4: Validation (Claude)
    {"description": "Review and test code", "ai": "claude"}
]
```

### 4. Error Handling

```python
# System automatically falls back to other AIs
result = await coordinator.delegate_task(
    task,
    preferred_ai="claude"  # If Claude fails, tries Gemini, then ChatGPT
)

# Check which AI was actually used
print(f"Task handled by: {result['ai_used']}")
```

---

## 🔧 Troubleshooting

### Issue: "No AI service available"

**Cause:** API keys not loaded or all AIs failed

**Solution:**
```bash
# Check .env file exists
ls -la .env

# Verify keys are set
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Keys loaded:', bool(os.getenv('ANTHROPIC_API_KEY')))"

# Test individual AI connections
python simple_3ai_test.py
```

### Issue: "Rate limit exceeded"

**Cause:** Too many requests to API

**Solution:**
```python
# Add delays between requests
import asyncio

for task in tasks:
    result = await coordinator.delegate_task(task)
    await asyncio.sleep(1)  # 1 second delay
```

### Issue: "Wrong AI selected"

**Cause:** Task type not specified or misclassified

**Solution:**
```python
# Explicitly specify the AI
result = await coordinator.delegate_task(
    task,
    preferred_ai="claude"  # Force Claude
)

# Or specify correct task type
task = {
    "prompt": "Write code",
    "type": "code_generation"  # This will select Claude
}
```

### Issue: "Unicode encoding error on Windows"

**Cause:** Windows console can't display emojis

**Solution:**
```bash
# Run with UTF-8 encoding
python -X utf8 simple_3ai_test.py

# Or in PowerShell
$env:PYTHONIOENCODING = "utf-8"
python simple_3ai_test.py
```

---

## 🎮 Using with Claude Code CLI

### How Claude Code (CLI) Interacts with MCP

When you're using Claude Code (the CLI tool you're using right now), here's how it can leverage the MCP multi-AI system:

#### Method 1: Direct Python Script Execution

```bash
# Claude Code can run Python scripts that use MCP
python examples_multi_ai_usage.py

# Or run custom collaboration scripts
python my_custom_multi_ai_task.py
```

#### Method 2: Through MCP Server

Claude Code can connect to the MCP server and use the tools:

```python
# This is what happens behind the scenes
# when Claude Code uses MCP:

from mcp import ClientSession
from mcp.client.stdio import stdio_client

async with stdio_client(...) as (read, write):
    async with ClientSession(read, write) as session:
        # Claude Code can now use MCP tools
        await session.call_tool("query_ai", {
            "ai": "gemini",
            "prompt": "Translate documentation to Japanese"
        })
```

#### Method 3: Collaborative Commands

You can ask Claude Code to collaborate with other AIs:

```
User: "Claude, can you work with Gemini to create documentation for this code?"

Claude Code: "I'll write the code first, then ask Gemini to create the documentation."
[Executes Python script using MCP to delegate to Gemini]
```

---

## 📊 Real-World Use Cases

### Use Case 1: EDINET Data Analysis

```python
# Complete workflow for analyzing financial reports
steps = [
    {
        "description": "Download and parse XBRL data from EDINET",
        "ai": "claude",
        "type": "code_generation"
    },
    {
        "description": "Calculate financial ratios and identify trends",
        "ai": "openai",
        "type": "data_analysis"
    },
    {
        "description": "Generate investor report in Japanese and English",
        "ai": "gemini",
        "type": "creative_writing"
    },
    {
        "description": "Create unit tests for the analysis code",
        "ai": "claude",
        "type": "code_generation"
    }
]

result = await coordinator.collaborative_task(
    "Complete EDINET financial analysis pipeline",
    steps
)
```

### Use Case 2: Company Ranking System

```python
# Improve the ranking algorithm
steps = [
    {
        "description": "Review current ROIC calculation methodology",
        "ai": "openai",
        "type": "math"
    },
    {
        "description": "Optimize the Python ranking code",
        "ai": "claude",
        "type": "code_generation"
    },
    {
        "description": "Create explanation document for stakeholders",
        "ai": "gemini",
        "type": "creative_writing"
    }
]
```

### Use Case 3: Bug Fixing

```python
# Find and fix bugs collaboratively
steps = [
    {
        "description": "Identify bugs in the codebase",
        "ai": "claude",
        "type": "code_review"
    },
    {
        "description": "Analyze root cause and suggest fixes",
        "ai": "openai",
        "type": "reasoning"
    },
    {
        "description": "Implement the fixes",
        "ai": "claude",
        "type": "code_generation"
    },
    {
        "description": "Update documentation with fix details",
        "ai": "gemini",
        "type": "creative_writing"
    }
]
```

---

## 📈 Performance & Cost Optimization

### Token Usage

Different AIs have different token costs:

| AI | Cost (per 1M tokens) | Best For | When to Use |
|----|---------------------|----------|-------------|
| **Claude** | $$$ | Code, precision | Complex coding tasks |
| **Gemini** | $ | Writing, docs | Documentation, translation |
| **ChatGPT** | $$ | Analysis, math | Data analysis, calculations |

### Optimization Tips

1. **Use the right AI for the job** - Saves money and gets better results
2. **Share context efficiently** - Avoid repeating same information
3. **Cache results** - Don't re-query for same information
4. **Batch similar tasks** - Process multiple items in one request

```python
# Good: Batch processing
prompt = "Analyze these companies: Toyota, Honda, Nissan"
result = await coordinator.delegate_task({"prompt": prompt})

# Bad: Individual requests
for company in ["Toyota", "Honda", "Nissan"]:
    result = await coordinator.delegate_task({"prompt": f"Analyze {company}"})
```

---

## 🔐 Security Considerations

### API Key Protection

- ✅ **DO**: Store keys in `.env` file (already done)
- ✅ **DO**: Add `.env` to `.gitignore` (already done)
- ❌ **DON'T**: Hard-code keys in Python files
- ❌ **DON'T**: Commit `.env` to git

### Data Privacy

```python
# Be careful with sensitive data
sensitive_data = "Company financial secrets..."

# Don't send sensitive data to AIs unless:
# 1. You have permission
# 2. AI provider's terms allow it
# 3. Data is properly anonymized 
```

---

## 📚 Additional Resources

### Files in This Project

- `MCP_MULTI_AI_README_PK.md` - Quick reference guide
- `QUICK_START_3_AIS_PK.md` - Fast setup instructions
- `HOW_TO_USE_THREE_AIS_PK.md` - Detailed usage guide
- `examples_multi_ai_usage.py` - Code examples
- `simple_3ai_test.py` - Quick test script

### External Resources

- **MCP Protocol**: [https://modelcontextprotocol.io](https://modelcontextprotocol.io)
- **Claude API**: [https://docs.anthropic.com](https://docs.anthropic.com)
- **Gemini API**: [https://ai.google.dev/docs](https://ai.google.dev/docs)
- **OpenAI API**: [https://platform.openai.com/docs](https://platform.openai.com/docs)

---

## 🎉 Quick Start Commands

```bash
# Test if everything works
python simple_3ai_test.py

# Run example workflows
python examples_multi_ai_usage.py

# Create custom collaboration
python -c "
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def quick_test():
    load_dotenv()
    c = MultiAICoordinator()
    c.initialize_clients()
    r = await c.delegate_task({'prompt': 'Say hello', 'type': 'general'}, 'auto')
    print(f'{r[\"ai_used\"]}: {r[\"response\"]}')

asyncio.run(quick_test())
"
```

---

## ✅ Summary

You now have a complete MCP multi-AI collaboration system that:

- ✅ Connects Claude, Gemini, and ChatGPT
- ✅ Routes tasks to the best AI automatically
- ✅ Enables collaborative multi-step workflows
- ✅ Shares context between all AIs
- ✅ Includes fallback support
- ✅ Has comprehensive examples

### Next Steps

1. **Test the system**: Run `python simple_3ai_test.py`
2. **Explore examples**: Check `examples_multi_ai_usage.py`
3. **Create workflows**: Build custom collaboration scripts
4. **Integrate with projects**: Use in your EDINET/ranking work

---

**Questions?** Check the troubleshooting section or refer to the example scripts.

**Ready to use?** All API keys are configured - you're good to go! 🚀
