# 🚀 How to Use Claude, Gemini & ChatGPT Together - Step by Step!

## 📋 Quick Setup (5 Minutes!)

### Step 1: Get Your API Keys

1. **Claude API Key:**
   - Go to: https://console.anthropic.com/
   - Sign up/Login → API Keys → Create Key
   - Copy your key

2. **Gemini API Key:**
   - Go to: https://makersuite.google.com/app/apikey
   - Sign up/Login → Create API Key
   - Copy your key

3. **ChatGPT API Key:**
   - Go to: https://platform.openai.com/api-keys
   - Sign up/Login → Create new secret key
   - Copy your key

### Step 2: Save Your Keys

Create a file called `.env` in your project folder:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
GOOGLE_API_KEY=AIzaxxxxxxxxxxxxx
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
```

### Step 3: Install Requirements

Open Command Prompt and run:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
pip install python-dotenv anthropic google-generativeai openai mcp
```

---

## 🎯 Method 1: Direct Python Usage (Easiest!)

Create a new file `test_three_ais.py`:

```python
import asyncio
import os
from dotenv import load_dotenv

# Load your API keys
load_dotenv()

# Import the coordinator
from mcp_multi_ai_server import MultiAICoordinator

async def test_all_three():
    # Create coordinator
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    # Ask Claude to write code
    print("1. Asking Claude to write code...")
    result = await coordinator.delegate_task({
        "type": "code_generation",
        "prompt": "Write a Python function to calculate ROIC",
        "context": {}
    }, preferred_ai="claude")
    print(f"Claude says: {result['response'][:200]}...\n")
    
    # Ask Gemini to write documentation
    print("2. Asking Gemini to write docs...")
    result = await coordinator.delegate_task({
        "type": "creative_writing",
        "prompt": "Write a simple explanation of what ROIC means",
        "context": {}
    }, preferred_ai="gemini")
    print(f"Gemini says: {result['response'][:200]}...\n")
    
    # Ask ChatGPT to analyze data
    print("3. Asking ChatGPT to analyze...")
    result = await coordinator.delegate_task({
        "type": "data_analysis",
        "prompt": "What's a good ROIC percentage for a company?",
        "context": {}
    }, preferred_ai="openai")
    print(f"ChatGPT says: {result['response'][:200]}...\n")

# Run the test
asyncio.run(test_all_three())
```

**Run it:**
```bash
python test_three_ais.py
```

---

## 🤝 Method 2: Collaborative Task (All 3 Working Together!)

Create `collaborative_example.py`:

```python
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

load_dotenv()

async def build_ranking_system():
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    # Define a multi-step task
    result = await coordinator.collaborative_task(
        task_description="Improve the company ranking system",
        steps=[
            {
                "description": "Analyze current ranking formula and suggest improvements",
                "ai": "openai",  # ChatGPT is good at math
                "type": "data_analysis"
            },
            {
                "description": "Write optimized Python code for the new formula",
                "ai": "claude",  # Claude is best at coding
                "type": "code_generation"
            },
            {
                "description": "Create a user-friendly explanation for executives",
                "ai": "gemini",  # Gemini is great at writing
                "type": "creative_writing"
            }
        ]
    )
    
    # Print results
    print("=" * 50)
    print("COLLABORATIVE RESULT:")
    print("=" * 50)
    for step in result["steps"]:
        print(f"\nStep {step['step_number']}: {step['description']}")
        print(f"Handled by: {step['ai_used']}")
        print(f"Result: {step['result'][:300]}...")
    
    print("\n" + "=" * 50)
    print("FINAL SUMMARY:")
    print(result["final_output"])

asyncio.run(build_ranking_system())
```

---

## 💻 Method 3: Using MCP Server (Advanced)

### Start the MCP Server:
```bash
python mcp_multi_ai_server.py
```

### In Another Terminal, Use the Client:
```python
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioClientParameters

async def use_mcp():
    # Connect to the MCP server
    params = StdioClientParameters(
        command="python",
        args=["mcp_multi_ai_server.py"]
    )
    
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Use the tools
            result = await session.call_tool(
                "compare_ai_responses",
                {
                    "prompt": "What's the best database for financial data?",
                    "ais": ["claude", "gemini", "openai"]
                }
            )
            print(result[0].text)

import asyncio
asyncio.run(use_mcp())
```

---

## 🎯 Real Examples for Your Project

### Example 1: Analyze Your Excel Rankings
```python
async def analyze_rankings():
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    steps = [
        {
            "description": "Review the ROIC calculations in ranking_output_2025-08-08.xlsm",
            "ai": "openai",
            "type": "data_analysis"
        },
        {
            "description": "Write Python code to automate these calculations",
            "ai": "claude",
            "type": "code_generation"
        },
        {
            "description": "Create a report explaining the rankings",
            "ai": "gemini",
            "type": "creative_writing"
        }
    ]
    
    result = await coordinator.collaborative_task(
        "Analyze and improve ranking calculations",
        steps
    )
    return result
```

### Example 2: Process EDINET Data
```python
async def process_edinet():
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    # ChatGPT figures out what to extract
    analysis = await coordinator.delegate_task({
        "type": "data_analysis",
        "prompt": "What financial metrics should we extract from EDINET reports?",
    }, "openai")
    
    # Claude writes the extraction code
    code = await coordinator.delegate_task({
        "type": "code_generation",
        "prompt": f"Write Python code to extract: {analysis['response']}",
    }, "claude")
    
    # Gemini writes the documentation
    docs = await coordinator.delegate_task({
        "type": "creative_writing",
        "prompt": f"Document this EDINET extraction process: {code['response'][:500]}",
    }, "gemini")
    
    return {"analysis": analysis, "code": code, "docs": docs}
```

---

## 🔥 Quick Commands to Try NOW!

### 1. Test if everything works:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python -c "from mcp_multi_ai_server import MultiAICoordinator; print('✅ MCP Server Ready!')"
```

### 2. Run the examples:
```bash
python examples_multi_ai_usage.py
```

### 3. Quick test all three AIs:
```python
# Save this as quick_test.py and run it
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def quick_test():
    load_dotenv()
    coord = MultiAICoordinator()
    coord.initialize_clients()
    
    # Test each AI
    for ai, prompt in [
        ("claude", "Write hello world in Python"),
        ("gemini", "Write a haiku about coding"),
        ("openai", "What is 15% of 2500?")
    ]:
        try:
            result = await coord.delegate_task(
                {"type": "general", "prompt": prompt}, 
                preferred_ai=ai
            )
            print(f"✅ {ai.upper()} works: {result['response'][:100]}")
        except:
            print(f"❌ {ai.upper()} needs API key")

asyncio.run(quick_test())
```

---

## 🎨 Visual: How They Work Together

```
Your Request
     ↓
[MCP Coordinator]
     ↓
┌────────┼────────┐
↓        ↓        ↓
Claude  Gemini  ChatGPT
(Code)  (Docs)  (Math)
↓        ↓        ↓
└────────┼────────┘
     ↓
Combined Result
```

---

## 🚨 Troubleshooting

**"No API Key" Error:**
1. Check `.env` file exists
2. Make sure keys are correct
3. Run: `python -c "import os; print(os.getenv('OPENAI_API_KEY'))"`

**"Module not found" Error:**
```bash
pip install python-dotenv anthropic google-generativeai openai mcp
```

**"Connection failed" Error:**
- Check internet connection
- Check API key is valid
- Check you have API credits

---

## 📱 Contact Each AI Individually

```python
# Just Claude
result = await coordinator.delegate_task(
    {"prompt": "Your question"}, 
    preferred_ai="claude"
)

# Just Gemini
result = await coordinator.delegate_task(
    {"prompt": "Your question"}, 
    preferred_ai="gemini"
)

# Just ChatGPT
result = await coordinator.delegate_task(
    {"prompt": "Your question"}, 
    preferred_ai="openai"
)
```

---

## 🎯 START HERE - Simplest Test:

1. Create `simple_test.py`:
```python
print("Testing 3 AIs...")
# TODO: Add your test code here
```

2. Run it:
```bash
python simple_test.py
```

That's it! You're now using Claude, Gemini, and ChatGPT together! 🚀