@echo off
REM Simple batch file to use ChatGPT from command line
REM Usage: gpt "Your question"

if "%~1"=="" (
    echo Usage: gpt "Your question"
    echo Example: gpt "What is machine learning?"
    exit /b 1
)

python -c "from openai import OpenAI; import os; from dotenv import load_dotenv; load_dotenv(); client = OpenAI(); r = client.chat.completions.create(model='gpt-4o', messages=[{'role': 'user', 'content': '%*'}]); print(r.choices[0].message.content)"