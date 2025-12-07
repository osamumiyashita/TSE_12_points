# API Setup Guide for GCC9BOX v01

This guide explains how to set up and use Gemini and Claude APIs in the gcc9box_v01 workspace.

## Prerequisites

1. **Environment File**: Copy the `.env.example` file from the parent `ranking` directory to create your own `.env` file:
   ```bash
   cp ../../.env.example ../../.env
   ```

2. **API Keys**: Obtain API keys from:
   - **Google Gemini**: https://makersuite.google.com/app/apikey
   - **Anthropic Claude**: https://console.anthropic.com/

## Configuration

### Step 1: Set Up Environment Variables

Edit the `.env` file in the `ranking` directory (not in gcc9box_v01):

```env
# Google Gemini API Key
GOOGLE_API_KEY=your_actual_gemini_api_key_here

# Anthropic Claude API Key
ANTHROPIC_API_KEY=your_actual_claude_api_key_here
```

### Step 2: Install Required Packages

Add these packages to your requirements:

```bash
pip install google-generativeai anthropic python-dotenv
```

### Step 3: Load Environment Variables

In your Python code, load the environment variables at the top of your main application file:

```python
import os
from dotenv import load_dotenv

# Load environment variables from .env file
# Look for .env in the ranking directory (2 levels up)
env_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(dotenv_path=env_path)

# Access API keys
GEMINI_API_KEY = os.getenv('GOOGLE_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
```

## Usage Examples

### Using Google Gemini API

```python
import google.generativeai as genai

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Create a model instance
model = genai.GenerativeModel('gemini-pro')

# Generate content
response = model.generate_content("Analyze this financial scenario...")
print(response.text)
```

### Using Anthropic Claude API

```python
import anthropic

# Create Claude client
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Generate content
message = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Analyze this financial scenario..."}
    ]
)
print(message.content[0].text)
```

## Integration with GCC9BOX Application

You can integrate these APIs into your Streamlit application for features like:

1. **Scenario Analysis**: Use AI to analyze financial scenarios
2. **Recommendations**: Get AI-powered recommendations for parameter adjustments
3. **Report Generation**: Automatically generate insights from your calculations
4. **Natural Language Queries**: Allow users to ask questions about their scenarios

## Security Best Practices

1. **Never commit `.env` file**: The `.env` file is already in `.gitignore`
2. **Use environment variables**: Always load API keys from environment variables
3. **Rotate keys regularly**: Change your API keys periodically
4. **Monitor usage**: Keep track of API usage to avoid unexpected costs

## Troubleshooting

### API Key Not Found
If you get an error about missing API keys:
- Verify the `.env` file exists in the `ranking` directory
- Check that the key names match exactly (case-sensitive)
- Ensure `python-dotenv` is installed

### Import Errors
If you get import errors:
```bash
pip install --upgrade google-generativeai anthropic python-dotenv
```

### Path Issues
If the `.env` file is not being found, use an absolute path:
```python
from pathlib import Path
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
```
