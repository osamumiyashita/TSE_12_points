@echo off
echo ======================================
echo   Multi-AI MCP Server Setup
echo   Claude + Gemini + ChatGPT
echo ======================================
echo.

echo Step 1: Installing required packages...
pip install anthropic google-generativeai openai mcp

echo.
echo Step 2: Checking for API keys...
if not defined ANTHROPIC_API_KEY (
    echo WARNING: ANTHROPIC_API_KEY not set!
    echo Please add to your .env file or system environment
)
if not defined GOOGLE_API_KEY (
    echo WARNING: GOOGLE_API_KEY not set!
    echo Please add to your .env file or system environment
)
if not defined OPENAI_API_KEY (
    echo WARNING: OPENAI_API_KEY not set!
    echo Please add to your .env file or system environment
)

echo.
echo Step 3: Creating .env.example file...
echo ANTHROPIC_API_KEY=your_claude_api_key_here > .env.example
echo GOOGLE_API_KEY=your_gemini_api_key_here >> .env.example
echo OPENAI_API_KEY=your_chatgpt_api_key_here >> .env.example

echo.
echo ======================================
echo   Setup Complete!
echo ======================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Add your API keys to .env
echo 3. Run: python mcp_multi_ai_server.py
echo 4. Try examples: python examples_multi_ai_usage.py
echo.
pause