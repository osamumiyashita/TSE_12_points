# 🚀 ChatGPT & Codex CLI Setup Guide

Complete guide to using ChatGPT and Codex from the command line in your current directory.

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [ChatGPT CLI Usage](#chatgpt-cli-usage)
4. [Codex CLI Usage](#codex-cli-usage)
5. [Advanced Usage](#advanced-usage)
6. [Troubleshooting](#troubleshooting)

---

## ✅ Prerequisites

### 1. Check OpenAI Package (Already Installed ✓)
Your environment already has OpenAI 1.101.0 installed!

### 2. Verify API Key
Check your `.env` file has your OpenAI API key:

```bash
# Open .env file
notepad .env
```

Make sure this line exists:
```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

**Get your API key here:** https://platform.openai.com/api-keys

---

## 🚀 Quick Start

### Test ChatGPT CLI Now!

```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

python claude_2025-10-22_chatgpt_cli.py "Hello, ChatGPT! Tell me a joke."
```

### Test Codex CLI Now!

```bash
python claude_2025-10-22_codex_cli.py "Create a function to calculate factorial"
```

---

## 💬 ChatGPT CLI Usage

### Basic Usage

```bash
python claude_2025-10-22_chatgpt_cli.py "Your question here"
```

### Examples

**1. Ask a General Question:**
```bash
python claude_2025-10-22_chatgpt_cli.py "Explain quantum computing in simple terms"
```

**2. Get Help with a Problem:**
```bash
python claude_2025-10-22_chatgpt_cli.py "How do I fix a merge conflict in Git?"
```

**3. Writing Assistance:**
```bash
python claude_2025-10-22_chatgpt_cli.py "Write a professional email to decline a job offer"
```

**4. Analysis:**
```bash
python claude_2025-10-22_chatgpt_cli.py "What are the pros and cons of microservices?"
```

### Model Selection

**Use GPT-4 (default, most capable):**
```bash
python claude_2025-10-22_chatgpt_cli.py "Explain AI" --model gpt-4
```

**Use GPT-4 Turbo (faster, cheaper):**
```bash
python claude_2025-10-22_chatgpt_cli.py "Quick question" --model gpt-4-turbo
```

**Use GPT-3.5 Turbo (fastest, cheapest):**
```bash
python claude_2025-10-22_chatgpt_cli.py "Simple question" --model gpt-3.5-turbo
```

---

## 💻 Codex CLI Usage

### Basic Usage

```bash
python claude_2025-10-22_codex_cli.py "What to create"
```

### Code Generation Examples

**1. Python Function:**
```bash
python claude_2025-10-22_codex_cli.py "Create a function to sort a list using quicksort"
```

**2. JavaScript Code:**
```bash
python claude_2025-10-22_codex_cli.py "Create a React component for a login form" --language javascript
```

**3. API Development:**
```bash
python claude_2025-10-22_codex_cli.py "Create a REST API endpoint for user registration" --language python
```

**4. Algorithm Implementation:**
```bash
python claude_2025-10-22_codex_cli.py "Implement Dijkstra's shortest path algorithm" --language python
```

**5. Database Query:**
```bash
python claude_2025-10-22_codex_cli.py "Write SQL to get top 10 customers by revenue" --language sql
```

### Supported Languages

```bash
--language python      # Python (default)
--language javascript  # JavaScript/TypeScript
--language java        # Java
--language cpp         # C++
--language rust        # Rust
--language go          # Go
--language ruby        # Ruby
--language php         # PHP
--language sql         # SQL
```

### Complex Examples

**Full Web API:**
```bash
python claude_2025-10-22_codex_cli.py "Create a FastAPI endpoint with authentication, rate limiting, and error handling" --language python
```

**React Component:**
```bash
python claude_2025-10-22_codex_cli.py "Create a reusable data table component with sorting, filtering, and pagination" --language javascript
```

**Data Processing:**
```bash
python claude_2025-10-22_codex_cli.py "Create a pandas script to analyze sales data and create visualizations" --language python
```

---

## 🎯 Advanced Usage

### 1. Create an Alias (Optional)

**For PowerShell** (add to your profile):
```powershell
function chatgpt { python "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-22_chatgpt_cli.py" $args }
function codex { python "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-22_codex_cli.py" $args }
```

Then use simply:
```bash
chatgpt "What is AI?"
codex "Create a sorting function"
```

**For CMD** (create batch files):

Create `chatgpt.bat`:
```batch
@echo off
python "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-22_chatgpt_cli.py" %*
```

Create `codex.bat`:
```batch
@echo off
python "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_2025-10-22_codex_cli.py" %*
```

Save both in a directory that's in your PATH.

### 2. Pipe Output to Files

**Save response to file:**
```bash
python claude_2025-10-22_chatgpt_cli.py "Explain Docker" > docker_explanation.txt
```

**Save generated code:**
```bash
python claude_2025-10-22_codex_cli.py "Create a web scraper" > scraper.py
```

### 3. Interactive Mode (Create Your Own)

Create `claude_2025-10-22_interactive_chatgpt.py`:
```python
#!/usr/bin/env python3
import sys
sys.path.append(".")
from claude_2025_10_22_chatgpt_cli import chat

print("ChatGPT Interactive Mode")
print("Type 'exit' to quit\n")

while True:
    prompt = input("You: ")
    if prompt.lower() in ['exit', 'quit', 'q']:
        break
    print()
    chat(prompt)
    print("\n")
```

---

## 🔧 Troubleshooting

### Problem: "OPENAI_API_KEY not found"

**Solution:**
1. Open `.env` file in the current directory
2. Add your API key:
   ```env
   OPENAI_API_KEY=sk-proj-your-key-here
   ```
3. Make sure there are no spaces around the `=`

### Problem: "Rate limit exceeded"

**Solution:**
- Wait a few minutes
- Switch to GPT-3.5-turbo (cheaper, higher limits):
  ```bash
  python claude_2025-10-22_chatgpt_cli.py "question" --model gpt-3.5-turbo
  ```

### Problem: "Module 'openai' not found"

**Solution:**
```bash
pip install openai>=1.0.0
```

### Problem: "Connection timeout"

**Solution:**
- Check your internet connection
- Try again in a moment
- Verify API key is valid at https://platform.openai.com/api-keys

### Problem: "Model not found"

**Solution:**
Available models depend on your OpenAI account tier:
- `gpt-3.5-turbo` - Available to all
- `gpt-4` - Requires GPT-4 access
- `gpt-4-turbo` - Requires GPT-4 access

Check your available models at: https://platform.openai.com/account/limits

---

## 📊 Model Comparison

| Model | Speed | Cost | Quality | Best For |
|-------|-------|------|---------|----------|
| GPT-4 | Slow | High | Excellent | Complex tasks, accuracy critical |
| GPT-4-Turbo | Fast | Medium | Excellent | Most use cases |
| GPT-3.5-Turbo | Very Fast | Low | Good | Simple questions, quick answers |

---

## 💡 Tips & Best Practices

### 1. Be Specific in Your Prompts

**Bad:**
```bash
python claude_2025-10-22_codex_cli.py "make a function"
```

**Good:**
```bash
python claude_2025-10-22_codex_cli.py "Create a Python function that validates email addresses using regex, handles edge cases, and includes unit tests"
```

### 2. Specify Requirements for Code

```bash
python claude_2025-10-22_codex_cli.py "Create a REST API with: error handling, logging, authentication, rate limiting, and comprehensive docstrings" --language python
```

### 3. Use the Right Model

- **GPT-4**: Complex code, architecture decisions, critical tasks
- **GPT-4-Turbo**: General use, good balance
- **GPT-3.5-Turbo**: Simple questions, quick iterations

### 4. Iterative Development

```bash
# Step 1: Generate basic structure
python claude_2025-10-22_codex_cli.py "Create basic REST API structure with FastAPI"

# Step 2: Add features
python claude_2025-10-22_codex_cli.py "Add user authentication to the FastAPI app"

# Step 3: Add tests
python claude_2025-10-22_codex_cli.py "Create pytest tests for the FastAPI authentication"
```

---

## 🎓 Example Workflows

### Workflow 1: Quick Question & Answer

```bash
# Ask a question
python claude_2025-10-22_chatgpt_cli.py "What is the difference between Docker and Kubernetes?"

# Follow-up
python claude_2025-10-22_chatgpt_cli.py "Give me a practical example of when to use Kubernetes"
```

### Workflow 2: Code Development

```bash
# Generate initial code
python claude_2025-10-22_codex_cli.py "Create a Python class for managing user sessions" > session_manager.py

# Review and ask for improvements
python claude_2025-10-22_chatgpt_cli.py "Review this code and suggest improvements: [paste code]"

# Generate tests
python claude_2025-10-22_codex_cli.py "Create pytest tests for the SessionManager class" > test_session_manager.py
```

### Workflow 3: Learning & Exploration

```bash
# Learn a concept
python claude_2025-10-22_chatgpt_cli.py "Explain async/await in Python with examples"

# See it in action
python claude_2025-10-22_codex_cli.py "Create an async web scraper example" --language python

# Ask follow-up questions
python claude_2025-10-22_chatgpt_cli.py "What are common pitfalls with async in Python?"
```

---

## 📚 Additional Resources

### OpenAI Documentation
- API Reference: https://platform.openai.com/docs/api-reference
- Models: https://platform.openai.com/docs/models
- Best Practices: https://platform.openai.com/docs/guides/prompt-engineering

### Pricing
- Pricing Calculator: https://openai.com/pricing
- Usage Dashboard: https://platform.openai.com/account/usage

### Community
- OpenAI Forum: https://community.openai.com/
- GitHub Discussions: https://github.com/openai/openai-python/discussions

---

## 🎉 You're All Set!

Start using your CLI tools:

```bash
# Quick test
python claude_2025-10-22_chatgpt_cli.py "Tell me a programming joke"

# Generate some code
python claude_2025-10-22_codex_cli.py "Create a function to calculate fibonacci numbers"
```

**Need help?** Just ask ChatGPT! 😊

---

## 📝 Notes

- **Token Usage**: Each request shows token count - monitor for cost control
- **API Key Security**: Never commit your `.env` file to version control
- **Rate Limits**: Free tier has limits; paid tier has higher limits
- **Model Access**: GPT-4 requires explicit access from OpenAI

---

**Created:** 2025-10-22
**Author:** Claude AI
**Version:** 1.0
**Location:** G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking
