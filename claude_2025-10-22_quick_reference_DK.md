# ChatGPT & Codex CLI - Quick Reference Card

## Quick Commands (Copy & Paste Ready)

### ChatGPT CLI

```bash
# Basic usage
python claude_2025-10-22_chatgpt_cli.py "Your question here"

# With specific model
python claude_2025-10-22_chatgpt_cli.py "Question" --model gpt-3.5-turbo
python claude_2025-10-22_chatgpt_cli.py "Question" --model gpt-4-turbo
python claude_2025-10-22_chatgpt_cli.py "Question" --model gpt-4
```

### Codex CLI

```bash
# Basic usage (Python by default)
python claude_2025-10-22_codex_cli.py "Create a function to..."

# Specify language
python claude_2025-10-22_codex_cli.py "Create..." --language javascript
python claude_2025-10-22_codex_cli.py "Create..." --language python --model gpt-3.5-turbo
```

## Example Commands

### ChatGPT Examples

```bash
# General questions
python claude_2025-10-22_chatgpt_cli.py "What is Docker?"

# Coding help
python claude_2025-10-22_chatgpt_cli.py "Explain async/await in Python"

# Writing
python claude_2025-10-22_chatgpt_cli.py "Write a professional email about..."

# Analysis
python claude_2025-10-22_chatgpt_cli.py "Compare React vs Vue"
```

### Codex Examples

```bash
# Python
python claude_2025-10-22_codex_cli.py "Create a binary search function"

# JavaScript
python claude_2025-10-22_codex_cli.py "Create a React login component" --language javascript

# SQL
python claude_2025-10-22_codex_cli.py "Query top 10 users by revenue" --language sql

# FastAPI
python claude_2025-10-22_codex_cli.py "Create REST API endpoint for user auth"
```

## Model Pricing & Speed

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| gpt-3.5-turbo | ⚡⚡⚡ | $ | Quick questions, simple code |
| gpt-4-turbo | ⚡⚡ | $$ | Most tasks, good balance |
| gpt-4 | ⚡ | $$$ | Complex problems, critical code |

## Files Created

1. **claude_2025-10-22_chatgpt_cli.py** - ChatGPT command line tool
2. **claude_2025-10-22_codex_cli.py** - Code generation tool
3. **claude_2025-10-22_chatgpt_codex_cli_guide.md** - Full documentation
4. **claude_2025-10-22_quick_reference.md** - This file

## Setup Checklist

- [x] OpenAI package installed (v1.101.0)
- [ ] API key added to `.env` file
- [ ] Tested ChatGPT CLI
- [ ] Tested Codex CLI

## Add API Key

1. Open `.env` file in current directory
2. Add this line:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
3. Save the file

Get your key: https://platform.openai.com/api-keys

## Common Issues

**Problem:** "OPENAI_API_KEY not found"
**Fix:** Add your API key to `.env` file

**Problem:** "Rate limit exceeded"
**Fix:** Wait a few minutes or use gpt-3.5-turbo

**Problem:** Unicode errors
**Fix:** Already fixed! Scripts now handle Windows encoding.

## Pro Tips

1. **Save output to file:**
   ```bash
   python claude_2025-10-22_codex_cli.py "Create..." > output.py
   ```

2. **Use cheaper model for drafts:**
   ```bash
   python claude_2025-10-22_chatgpt_cli.py "Question" --model gpt-3.5-turbo
   ```

3. **Pipe multiple commands:**
   ```bash
   python claude_2025-10-22_codex_cli.py "Create function" > code.py
   python claude_2025-10-22_chatgpt_cli.py "Review this code: $(cat code.py)"
   ```

## Next Steps

1. Add your API key to `.env`
2. Run test command:
   ```bash
   python claude_2025-10-22_chatgpt_cli.py "Hello!"
   ```
3. Read full guide: `claude_2025-10-22_chatgpt_codex_cli_guide.md`

---

**Created:** 2025-10-22
**Location:** G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking
