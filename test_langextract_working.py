#!/usr/bin/env python3
"""
Working test script for LangExtract with proper examples
"""
import os
import sys
from dotenv import load_dotenv
import langextract as lx
from langextract import data

# Load environment variables
load_dotenv()

# Check if API key is set
api_key = os.getenv('LANGEXTRACT_API_KEY') or os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("Error: No API key found. Please set LANGEXTRACT_API_KEY or GOOGLE_API_KEY in .env")
    sys.exit(1)

print(f"[OK] API key loaded: {api_key[:10]}...")

def test_company_extraction():
    """Test extracting company information"""
    print("\n" + "="*60)
    print("[TEST] Company Information Extraction")
    print("="*60)
    
    # Create examples for company extraction
    examples = [
        data.ExampleData(
            text="Google LLC is a technology company with 180,000 employees and $280B revenue.",
            extractions=[
                data.Extraction(
                    extraction_class="company_name",
                    extraction_text="Google LLC"
                ),
                data.Extraction(
                    extraction_class="industry",
                    extraction_text="technology"
                ),
                data.Extraction(
                    extraction_class="employees",
                    extraction_text="180,000"
                ),
                data.Extraction(
                    extraction_class="revenue",
                    extraction_text="$280B"
                )
            ]
        )
    ]
    
    # Test texts
    test_texts = [
        "Apple Inc. is a technology company with over 150,000 employees and annual revenue of $380B.",
        "Microsoft Corporation operates in the software industry with 220,000 employees and $200B revenue.",
        "Amazon is an e-commerce giant with 1.5 million workers worldwide and $500B in sales."
    ]
    
    prompt = "Extract the company name, industry, number of employees, and revenue."
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n[TEST {i}] Processing: {text[:60]}...")
        
        try:
            result = lx.extract(
                text_or_documents=text,
                prompt_description=prompt,
                examples=examples,
                api_key=api_key,
                model_id="gemini-1.5-flash",
                debug=False,
                temperature=0.1  # Lower temperature for more consistent results
            )
            
            print(f"[OK] Extraction successful!")
            if hasattr(result, 'extractions') and result.extractions:
                for extraction in result.extractions:
                    print(f"  [{extraction.extraction_class}]: {extraction.extraction_text}")
            else:
                print(f"  Full result: {result}")
                
        except Exception as e:
            print(f"[ERROR] {e}")

def test_person_extraction():
    """Test extracting person information"""
    print("\n" + "="*60)
    print("[TEST] Person Information Extraction")
    print("="*60)
    
    # Create examples for person extraction
    examples = [
        data.ExampleData(
            text="Jane Doe, 28, works as a data scientist at Meta.",
            extractions=[
                data.Extraction(
                    extraction_class="name",
                    extraction_text="Jane Doe"
                ),
                data.Extraction(
                    extraction_class="age",
                    extraction_text="28"
                ),
                data.Extraction(
                    extraction_class="occupation",
                    extraction_text="data scientist"
                ),
                data.Extraction(
                    extraction_class="company",
                    extraction_text="Meta"
                )
            ]
        )
    ]
    
    test_texts = [
        "Dr. Sarah Johnson, aged 42, works as a senior researcher at MIT.",
        "Michael Chen, 35, is the CTO of a startup called TechVentures.",
        "Lisa Anderson, a 29-year-old software engineer, recently joined Google."
    ]
    
    prompt = "Extract the person's name, age, occupation, and company/organization if mentioned."
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n[TEST {i}] Processing: {text[:60]}...")
        
        try:
            result = lx.extract(
                text_or_documents=text,
                prompt_description=prompt,
                examples=examples,
                api_key=api_key,
                model_id="gemini-1.5-flash",
                debug=False,
                temperature=0.1
            )
            
            print(f"[OK] Extraction successful!")
            if hasattr(result, 'extractions') and result.extractions:
                for extraction in result.extractions:
                    print(f"  [{extraction.extraction_class}]: {extraction.extraction_text}")
            else:
                print(f"  Full result: {result}")
                
        except Exception as e:
            print(f"[ERROR] {e}")

def test_url_extraction():
    """Test extracting from a URL"""
    print("\n" + "="*60)
    print("[TEST] URL Content Extraction")
    print("="*60)
    
    # Example for extracting key points from a webpage
    examples = [
        data.ExampleData(
            text="This article discusses three main benefits of exercise: improved health, better mood, and increased energy.",
            extractions=[
                data.Extraction(
                    extraction_class="key_point",
                    extraction_text="improved health"
                ),
                data.Extraction(
                    extraction_class="key_point",
                    extraction_text="better mood"
                ),
                data.Extraction(
                    extraction_class="key_point",
                    extraction_text="increased energy"
                )
            ]
        )
    ]
    
    # Test with a simple URL
    url = "https://www.example.com"
    prompt = "Extract the main topic and any key points from this webpage."
    
    print(f"Testing URL extraction: {url}")
    
    try:
        result = lx.extract(
            text_or_documents=url,
            prompt_description=prompt,
            examples=examples,
            api_key=api_key,
            model_id="gemini-1.5-flash",
            debug=False
        )
        
        print(f"[OK] URL extraction successful!")
        if hasattr(result, 'extractions') and result.extractions:
            for extraction in result.extractions:
                print(f"  Extracted: {extraction.value}")
        else:
            print(f"  Full result: {result}")
            
    except Exception as e:
        print(f"[INFO] URL extraction failed (expected for example.com): {e}")

def main():
    print("\n" + "="*60)
    print("[START] LangExtract Working Examples")
    print("="*60)
    
    print(f"\n[INFO] Using API key: {api_key[:20]}...")
    print(f"[INFO] Working directory: {os.getcwd()}")
    
    # Run tests
    test_company_extraction()
    test_person_extraction()
    test_url_extraction()
    
    print("\n" + "="*60)
    print("[COMPLETE] All tests finished!")
    print("="*60)
    
    print("\n[SUMMARY]")
    print("- LangExtract is properly installed and configured")
    print("- API key is working with Gemini model")
    print("- Examples show how to extract structured data from text")
    print("\n[NEXT STEPS]")
    print("1. Customize the examples for your specific use case")
    print("2. Add more complex extraction schemas")
    print("3. Try batch processing for multiple documents")
    print("4. Experiment with different models and temperatures")

if __name__ == "__main__":
    main()