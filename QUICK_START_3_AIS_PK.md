# 🚀 QUICKEST WAY TO USE 3 AIs - Just Add Keys!

## Step 1: Open .env File

Open this file in Notepad:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\.env
```

## Step 2: Add Your 3 API Keys

Replace the example text with your ACTUAL keys:

```env
ANTHROPIC_API_KEY=sk-ant-YOUR-REAL-KEY-HERE
GOOGLE_API_KEY=AIzaYOUR-REAL-KEY-HERE
OPENAI_API_KEY=sk-YOUR-REAL-KEY-HERE
```

### Where to get keys:
- **Claude:** https://console.anthropic.com/ → API Keys
- **Gemini:** https://makersuite.google.com/app/apikey → Create API Key
- **ChatGPT:** https://platform.openai.com/api-keys → Create new secret key

## Step 3: Save the File

Just save (Ctrl+S) - that's it!

## Step 4: Test It Works

Open Command Prompt and run:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python simple_3ai_test.py
```

## ✅ DONE! Now Use Them:

```python
# Quick example - save as test.py
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def ask_all_three():
    load_dotenv()  # This loads your .env file
    
    coord = MultiAICoordinator()
    coord.initialize_clients()
    
    # Ask Claude
    result = await coord.delegate_task(
        {"prompt": "Write hello world in Python", "type": "general"}, 
        preferred_ai="claude"
    )
    print("Claude:", result['response'])
    
    # Ask Gemini  
    result = await coord.delegate_task(
        {"prompt": "Say hello in Japanese", "type": "general"}, 
        preferred_ai="gemini"
    )
    print("Gemini:", result['response'])
    
    # Ask ChatGPT
    result = await coord.delegate_task(
        {"prompt": "What is 2+2?", "type": "general"}, 
        preferred_ai="openai"
    )
    print("ChatGPT:", result['response'])

asyncio.run(ask_all_three())
```

## That's ALL! Your 3 AIs work now! 🎉