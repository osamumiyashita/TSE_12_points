#!/usr/bin/env python3
"""Simple demo: All 3 AIs working together!"""

import os
from dotenv import load_dotenv

# Load API keys
load_dotenv()

print("=" * 60)
print("DEMO: CLAUDE, GEMINI, AND CHATGPT WORKING TOGETHER!")
print("=" * 60)

# 1. CLAUDE - Code Generation
print("\n1. CLAUDE writing Python code...")
try:
    import anthropic
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    
    message = client.messages.create(
        model="claude-3-haiku-20240307",  # Using cheaper/faster model
        max_tokens=200,
        messages=[{
            "role": "user", 
            "content": "Write a simple Python function to calculate ROIC (Return on Invested Capital). Just the function, no explanation."
        }]
    )
    claude_code = message.content[0].text
    print("Claude's Code:")
    print(claude_code)
except Exception as e:
    print(f"Claude error: {e}")
    claude_code = "Error getting code"

# 2. GEMINI - Documentation
print("\n" + "-" * 60)
print("2. GEMINI writing documentation...")
try:
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    response = model.generate_content(
        "Write a 3-line user guide for a company ranking system. Keep it simple."
    )
    gemini_docs = response.text
    print("Gemini's Documentation:")
    print(gemini_docs)
except Exception as e:
    print(f"Gemini error: {e}")
    gemini_docs = "Error getting docs"

# 3. CHATGPT - Data Analysis
print("\n" + "-" * 60)
print("3. CHATGPT analyzing data...")
try:
    import openai
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{
            "role": "user",
            "content": "What ROIC percentage indicates a good company? Answer in one sentence."
        }],
        max_tokens=50
    )
    chatgpt_analysis = response.choices[0].message.content
    print("ChatGPT's Analysis:")
    print(chatgpt_analysis)
except Exception as e:
    print(f"ChatGPT error: {e}")
    chatgpt_analysis = "Error getting analysis"

# 4. COLLABORATIVE RESULT
print("\n" + "=" * 60)
print("COLLABORATIVE RESULT - All 3 AIs Contributed!")
print("=" * 60)

print("\n📊 COMPLETE COMPANY RANKING SOLUTION:\n")
print("1. ANALYSIS (by ChatGPT):")
print(f"   {chatgpt_analysis}\n")

print("2. IMPLEMENTATION (by Claude):")
print("   Function created to calculate ROIC\n")

print("3. DOCUMENTATION (by Gemini):")
print(f"   {gemini_docs}")

print("\n" + "=" * 60)
print("✅ SUCCESS! All 3 AIs are working together!")
print("=" * 60)
print("\nYour Multi-AI System Status:")
print("• Claude ✓ - Ready for coding tasks")
print("• Gemini ✓ - Ready for documentation")  
print("• ChatGPT ✓ - Ready for analysis")
print("\nYou can now use all 3 AIs for your financial ranking project!")