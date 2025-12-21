@echo off
REM Simple batch file to use GPT-5 from command line
REM Usage: gpt5 "Your question"

if "%~1"=="" (
    echo Usage: gpt5 "Your question"
    echo Example: gpt5 "Explain quantum computing"
    exit /b 1
)

python -c "from openai import OpenAI; import os; from dotenv import load_dotenv; load_dotenv(); client = OpenAI(); r = client.chat.completions.create(model='gpt-5', messages=[{'role': 'user', 'content': '%*'}]); print(r.choices[0].message.content)"