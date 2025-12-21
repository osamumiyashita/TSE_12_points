#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify Gemini 3 Pro is working correctly
This will test the connection and model availability
"""

import os
import sys
from dotenv import load_dotenv
import google.generativeai as genai

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def test_gemini_3_pro():
    """Test Gemini 3 Pro connection and functionality"""

    print("=" * 60)
    print("Gemini 3 Pro Connection Test")
    print("=" * 60)

    # Step 1: Load environment variables
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("❌ ERROR: GOOGLE_API_KEY not found in .env file")
        return False

    print("✅ API Key found")

    # Step 2: Configure Gemini
    try:
        genai.configure(api_key=api_key)
        print("✅ Gemini API configured")
    except Exception as e:
        print(f"❌ Failed to configure Gemini API: {e}")
        return False

    # Step 3: List available models
    print("\n" + "=" * 60)
    print("Available Gemini Models:")
    print("=" * 60)

    try:
        available_models = []
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                available_models.append(model.name)
                print(f"  - {model.name}")

        print(f"\n✅ Found {len(available_models)} models supporting content generation")
    except Exception as e:
        print(f"❌ Failed to list models: {e}")
        return False

    # Step 4: Test Gemini 3 Pro specifically
    print("\n" + "=" * 60)
    print("Testing Gemini 3 Pro Preview")
    print("=" * 60)

    model_name = 'gemini-3-pro-preview'

    # Check if model is in the list
    full_model_name = f"models/{model_name}"
    if full_model_name not in available_models:
        print(f"⚠️  WARNING: {model_name} not found in available models list")
        print(f"   This might mean:")
        print(f"   1. Your API key doesn't have access to Gemini 3 Pro")
        print(f"   2. The model is not yet available in your region")
        print(f"   3. Your account needs to be upgraded")
        print(f"\nAvailable models were:")
        for m in available_models:
            print(f"   - {m}")
        return False

    print(f"✅ Model {model_name} is available")

    # Step 5: Initialize the model
    try:
        model = genai.GenerativeModel(model_name)
        print(f"✅ Model initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize model: {e}")
        return False

    # Step 6: Test with a simple query
    print("\n" + "=" * 60)
    print("Testing Model Response")
    print("=" * 60)

    test_prompt = "Say 'Hello from Gemini 3 Pro!' and confirm you are working."

    try:
        print(f"\nSending test prompt: '{test_prompt}'")
        response = model.generate_content(test_prompt)
        print(f"\n✅ Response received:")
        print(f"   {response.text}")

    except Exception as e:
        print(f"❌ Failed to generate content: {e}")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error details: {str(e)}")
        return False

    # Step 7: Final verification
    print("\n" + "=" * 60)
    print("FINAL RESULT")
    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print(f"✅ Gemini 3 Pro ({model_name}) is working 100%")
    print("=" * 60)

    return True

if __name__ == "__main__":
    success = test_gemini_3_pro()
    sys.exit(0 if success else 1)
