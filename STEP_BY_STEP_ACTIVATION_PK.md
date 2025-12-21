# 🎯 Complete Step-by-Step Guide to Activate MCP for Claude, Gemini & ChatGPT

## 📋 What You'll Need (5 things)
1. ✅ Your computer (Windows) 
2. ✅ Internet connection
3. ✅ Email address (for API signups)
4. ✅ Credit card (some APIs need it, but have free tiers)
5. ✅ 15 minutes of time

---

# 🔧 PART 1: GET YOUR API KEYS

## Step 1: Get Claude API Key (3 minutes)

### 1.1 Open your browser and go to:
```
https://console.anthropic.com/
```

### 1.2 Sign up or Login
- Click **"Sign up"** if new
- Enter your email
- Verify your email

### 1.3 Get your API key
- Click **"API Keys"** in left menu
- Click **"Create Key"** button
- Name it: "My MCP Project"
- Click **"Create"**
- **COPY THE KEY!** (starts with `sk-ant-`)
- Save it somewhere safe!

![Claude Key Example]
```
sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Step 2: Get Gemini API Key (3 minutes)

### 2.1 Open new tab and go to:
```
https://makersuite.google.com/app/apikey
```

### 2.2 Sign in with Google
- Use your Gmail account
- Accept terms if asked

### 2.3 Create API key
- Click **"Create API Key"** button
- Select **"Create API key in new project"**
- Wait 5 seconds
- **COPY THE KEY!** (starts with `AIza`)
- Save it!

![Gemini Key Example]
```
AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Step 3: Get ChatGPT API Key (3 minutes)

### 3.1 Open new tab and go to:
```
https://platform.openai.com/api-keys
```

### 3.2 Sign up or Login
- Click **"Sign up"** if new
- Enter email and password
- Verify email if needed

### 3.3 Create API key
- Click **"+ Create new secret key"**
- Name it: "MCP Integration"
- Click **"Create secret key"**
- **COPY THE KEY!** (starts with `sk-`)
- Save it!

![OpenAI Key Example]
```
sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

# 💾 PART 2: SAVE YOUR KEYS

## Step 4: Create .env File (2 minutes)

### 4.1 Open Notepad
- Press `Windows + R`
- Type `notepad`
- Press Enter

### 4.2 Type this EXACTLY (replace with YOUR keys):
```
ANTHROPIC_API_KEY=sk-ant-YOUR-ACTUAL-KEY-HERE
GOOGLE_API_KEY=AIzaYOUR-ACTUAL-KEY-HERE
OPENAI_API_KEY=sk-YOUR-ACTUAL-KEY-HERE
```

### 4.3 Save the file
- Click **File → Save As**
- Navigate to: `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking`
- **IMPORTANT:** 
  - File name: `.env` (yes, with the dot!)
  - Save as type: **All Files (*.*)**
  - Click **Save**

---

# 📦 PART 3: INSTALL SOFTWARE

## Step 5: Install Required Packages (3 minutes)

### 5.1 Open Command Prompt
- Press `Windows + R`
- Type `cmd`
- Press Enter

### 5.2 Go to your project folder
Copy and paste this command:
```cmd
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
```
Press Enter

### 5.3 Install packages
Copy and paste this command:
```cmd
pip install python-dotenv anthropic google-generativeai openai mcp
```
Press Enter and wait for installation (2-3 minutes)

You should see:
```
Successfully installed anthropic-0.x.x google-generativeai-0.x.x openai-1.x.x ...
```

---

# ✅ PART 4: TEST EVERYTHING

## Step 6: Run the Test (1 minute)

### 6.1 In the same Command Prompt, type:
```cmd
python simple_3ai_test.py
```
Press Enter

### 6.2 You should see:
```
==================================================
🤖 TESTING YOUR 3 AI ASSISTANTS
==================================================

🔑 Checking API Keys:
✅ Claude API key found
✅ Gemini API key found
✅ ChatGPT API key found

🚀 3 AI(s) ready to use: claude, gemini, openai

🧪 TESTING EACH AI
==================================================

🧑‍💻 Testing Claude...
✅ Claude works! Response: Hello from Claude!

✍️ Testing Gemini...
✅ Gemini works! Response: Hello from Gemini!

🧮 Testing ChatGPT...
✅ ChatGPT works! Response: Hello from ChatGPT!

📊 TEST RESULTS SUMMARY
==================================================

✅ Working AIs (3):
   • CLAUDE: Ready to use!
   • GEMINI: Ready to use!
   • OPENAI: Ready to use!

🎉 Great! You can use multiple AIs together!
```

---

# 🎮 PART 5: USE THE MCP SERVER

## Step 7: Start Using the AIs (Ready to go!)

### Option A: Simple Test
Create a new file `my_test.py`:
```python
import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def test():
    load_dotenv()
    coord = MultiAICoordinator()
    coord.initialize_clients()
    
    # Ask Claude
    result = await coord.delegate_task({
        "type": "code_generation",
        "prompt": "Write a hello world function"
    }, preferred_ai="claude")
    
    print("Claude says:", result['response'])

asyncio.run(test())
```

Run it:
```cmd
python my_test.py
```

### Option B: Run Full Examples
```cmd
python examples_multi_ai_usage.py
```

### Option C: Start MCP Server
```cmd
python mcp_multi_ai_server.py
```

---

# 🚨 TROUBLESHOOTING

## If you see "API key not found":
1. Check `.env` file exists in the right folder
2. Make sure you saved it as `.env` not `.env.txt`
3. Check keys are correct (no extra spaces)

## If you see "Module not found":
Run this again:
```cmd
pip install python-dotenv anthropic google-generativeai openai mcp
```

## If you see "Invalid API key":
1. Check you copied the FULL key
2. Make sure no spaces before/after the key
3. Try generating a new key

## If you see "Rate limit" or "Quota exceeded":
1. Wait 1 minute and try again
2. Check if your API account has credits
3. Use free tier limits

---

# ✅ SUCCESS CHECKLIST

Check each item:
- [ ] Got Claude API key (starts with `sk-ant-`)
- [ ] Got Gemini API key (starts with `AIza`)
- [ ] Got ChatGPT API key (starts with `sk-`)
- [ ] Created `.env` file with all 3 keys
- [ ] Installed packages with pip
- [ ] Ran `simple_3ai_test.py` successfully
- [ ] All 3 AIs responded with "Hello"

If all checked ✅ = **YOU'RE READY!**

---

# 🎯 WHAT TO DO NEXT

Now that everything works:

1. **Try the examples:**
   ```cmd
   python examples_multi_ai_usage.py
   ```

2. **Use for your project:**
   - Claude: Fix your Python code
   - Gemini: Write Japanese reports
   - ChatGPT: Analyze financial data

3. **Read the guide:**
   Open `HOW_TO_USE_THREE_AIS.md`

---

# 📞 QUICK REFERENCE

**Your project folder:**
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking
```

**Test command:**
```cmd
python simple_3ai_test.py
```

**Examples command:**
```cmd
python examples_multi_ai_usage.py
```

**Start MCP server:**
```cmd
python mcp_multi_ai_server.py
```

---

**🎉 Congratulations! You now have 3 AIs working together!**