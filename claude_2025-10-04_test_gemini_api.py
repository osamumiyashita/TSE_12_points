#!/usr/bin/env python3
"""Test script to verify Gemini API access"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Get API key from environment
api_key = os.getenv('GOOGLE_API_KEY')

if not api_key:
    print("❌ GOOGLE_API_KEY not found in .env file")
    exit(1)

print(f"✅ API Key found: {api_key[:10]}...")

try:
    # Configure Gemini
    genai.configure(api_key=api_key)

    # Test with a simple prompt
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content("Say 'Hello from Gemini MCP!'")

    print(f"✅ Gemini Response: {response.text}")
    print("✅ Gemini API is working correctly!")

except Exception as e:
    print(f"❌ Error connecting to Gemini: {e}")
    exit(1)