# EDINET API Key Setup Guide

## 🔑 Quick Setup

### Step 1: Open .env file
The `.env` file is located in your current directory:
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\.env
```

### Step 2: Find the EDINET section
Look for line 119 which says:
```
EDINET_API_KEY=YOUR_EDINET_API_KEY_HERE
```

### Step 3: Replace with your API key
Replace `YOUR_EDINET_API_KEY_HERE` with your actual EDINET API key from https://disclosure.edinet-fsa.go.jp/

Example:
```
EDINET_API_KEY=abc123def456ghi789jkl012mno345pqr678stu901vwx234
```

### Step 4: Save the file
Save the `.env` file and close it.

## ✅ Verification

To verify your API key is working:

```python
# Test from Python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('EDINET_API_KEY')
print(f"API Key loaded: {'Yes' if api_key and api_key != 'YOUR_EDINET_API_KEY_HERE' else 'No'}")
```

Or from command line:
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key:', 'Configured' if os.getenv('EDINET_API_KEY') != 'YOUR_EDINET_API_KEY_HERE' else 'Not configured')"
```

## 🔒 Security Notes

1. **Never commit .env to git** - It's already in .gitignore
2. **Keep your API key secret** - Don't share it publicly
3. **The .env file contains other sensitive keys** - Handle with care

## 📋 Environment Variables Set

After adding your API key, these variables are available:

| Variable | Description |
|----------|-------------|
| `EDINET_API_KEY` | Your EDINET API key |
| `EDINET_API_BASE_URL` | API base URL (default set) |
| `EDINET_API_RATE_LIMIT` | Requests per second (1) |
| `EDINET_DOWNLOAD_DIR` | Where files are downloaded |
| `EDINET_POSTGRES_HOST` | Database host (localhost) |
| `EDINET_POSTGRES_DB` | Database name (edinet) |
| `EDINET_POSTGRES_USER` | Database user (postgres) |
| `EDINET_POSTGRES_PASSWORD` | Database password |

## 🚀 Using the API Key

Once configured, the EDINET downloader will automatically use your API key:

```python
from claude_2025_10_16_edinet_api_auto_downloader import EDINET_API_company_info_download

# The function will automatically use the API key from .env
results = EDINET_API_company_info_download("1929", "5years")
```

## ❓ FAQ

**Q: Do I need an API key?**
A: No, EDINET API works without a key but may have rate limits.

**Q: Where do I get an API key?**
A: Register at https://disclosure.edinet-fsa.go.jp/

**Q: What if I don't add the key?**
A: The system will still work using public API access.

**Q: Is the key shared across projects?**
A: No, this .env file is specific to this directory.

---
*Setup Guide Created: October 16, 2025*