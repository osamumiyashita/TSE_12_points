#!/usr/bin/env python3
"""
Test script for LangExtract with Gemini and ChatGPT
"""
import os
import sys
from dotenv import load_dotenv
import langextract as lx
from pydantic import BaseModel, Field
from typing import Optional, List

# Load environment variables
load_dotenv()

# Check if API key is set
api_key = os.getenv('LANGEXTRACT_API_KEY') or os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("Error: No API key found. Please set LANGEXTRACT_API_KEY or GOOGLE_API_KEY in .env")
    sys.exit(1)

print(f"[OK] API key loaded: {api_key[:10]}...")

# Define a simple schema for extraction
class PersonInfo(BaseModel):
    name: str = Field(description="Person's name")
    age: Optional[int] = Field(description="Person's age if mentioned")
    occupation: Optional[str] = Field(description="Person's occupation if mentioned")

class CompanyInfo(BaseModel):
    company_name: str = Field(description="Company name")
    industry: Optional[str] = Field(description="Industry or sector")
    revenue: Optional[str] = Field(description="Revenue if mentioned")
    employees: Optional[int] = Field(description="Number of employees if mentioned")

# Test samples
test_samples = [
    {
        "text": "John Smith, 35, is the CEO of TechCorp, a software company with 500 employees and $50M in annual revenue.",
        "schema": CompanyInfo,
        "description": "Company extraction"
    },
    {
        "text": "Dr. Sarah Johnson, aged 42, works as a senior researcher at the university.",
        "schema": PersonInfo,
        "description": "Person extraction"
    }
]

def test_extraction():
    """Test LangExtract with different schemas"""
    
    print("\n" + "="*60)
    print("[START] Testing LangExtract")
    print("="*60)
    
    # Test with simple prompt-based extraction
    test_texts = [
        "John Smith, 35, is the CEO of TechCorp, a software company with 500 employees and $50M in annual revenue.",
        "Dr. Sarah Johnson, aged 42, works as a senior researcher at the university."
    ]
    
    prompts = [
        "Extract the company name, industry, number of employees, and revenue.",
        "Extract the person's name, age, and occupation."
    ]
    
    for i, (text, prompt) in enumerate(zip(test_texts, prompts), 1):
        print(f"\n[TEST] Test {i}")
        print(f"Input text: {text[:100]}...")
        print(f"Prompt: {prompt}")
        
        try:
            # Extract using LangExtract with the correct parameters
            result = lx.extract(
                text_or_documents=text,
                prompt_description=prompt,
                api_key=api_key,
                model_id="gemini-1.5-flash",
                debug=False
            )
            
            print(f"[OK] Extraction successful!")
            print(f"Result: {result}")
            if hasattr(result, 'extractions'):
                print(f"Extractions: {result.extractions}")
            
        except Exception as e:
            print(f"[ERROR] Error: {e}")
            print(f"Error type: {type(e).__name__}")
            
            # Try with OpenAI if Gemini fails
            if os.getenv('OPENAI_API_KEY'):
                print("\n[RETRY] Trying with OpenAI...")
                try:
                    # Configure for OpenAI
                    from langextract.inference import OpenAILanguageModel
                    result = lx.extract(
                        text_or_documents=text,
                        prompt_description=prompt,
                        api_key=os.getenv('OPENAI_API_KEY'),
                        model_id="gpt-3.5-turbo",
                        language_model_type=OpenAILanguageModel,
                        debug=False
                    )
                    print(f"[OK] OpenAI extraction successful!")
                    print(f"Result: {result}")
                except Exception as e2:
                    print(f"[ERROR] OpenAI also failed: {e2}")

def test_batch_extraction():
    """Test batch extraction"""
    print("\n" + "="*60)
    print("[RETRY] Testing Batch Extraction")
    print("="*60)
    
    texts = [
        "Apple Inc. is a technology company with over 150,000 employees.",
        "Microsoft Corporation operates in the software industry with $200B revenue.",
        "Amazon is an e-commerce giant with 1.5 million workers worldwide."
    ]
    
    prompt = "Extract the company name, industry, and any mentioned metrics (employees, revenue)."
    
    try:
        results = []
        for text in texts:
            result = lx.extract(
                text_or_documents=text,
                prompt_description=prompt,
                api_key=api_key,
                model_id="gemini-1.5-flash",
                debug=False
            )
            results.append(result)
            print(f"[OK] Processed: {text[:50]}...")
        
        print(f"\n[STATS] Total extracted: {len(results)} companies")
        
    except Exception as e:
        print(f"[ERROR] Batch extraction error: {e}")

def check_environment():
    """Check environment setup"""
    print("\n" + "="*60)
    print("[CHECK] Environment Check")
    print("="*60)
    
    env_vars = {
        "LANGEXTRACT_API_KEY": os.getenv('LANGEXTRACT_API_KEY'),
        "GOOGLE_API_KEY": os.getenv('GOOGLE_API_KEY'),
        "OPENAI_API_KEY": os.getenv('OPENAI_API_KEY'),
        "LANGEXTRACT_DIR": os.getenv('LANGEXTRACT_DIR')
    }
    
    for key, value in env_vars.items():
        if value:
            display_value = value[:20] + "..." if len(value) > 20 else value
            print(f"[OK] {key}: {display_value}")
        else:
            print(f"[ERROR] {key}: Not set")
    
    print(f"\n[DIR] Working directory: {os.getcwd()}")
    print(f"[PYTHON] Python version: {sys.version}")
    print(f"[PACKAGE] LangExtract version: {lx.__version__ if hasattr(lx, '__version__') else 'Unknown'}")

if __name__ == "__main__":
    print("[START] LangExtract Test Script")
    print("="*60)
    
    # Check environment first
    check_environment()
    
    # Run extraction tests
    test_extraction()
    
    # Run batch test
    test_batch_extraction()
    
    print("\n" + "="*60)
    print("[OK] All tests completed!")
    print("="*60)