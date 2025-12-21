#!/usr/bin/env python3
"""
Simple LangExtract Demo - Ready to Use Examples
"""
import langextract as lx
from langextract import data
from dotenv import load_dotenv
import os

# Load environment
load_dotenv()

# Disable debug to avoid Unicode issues
import logging
logging.getLogger('langextract').setLevel(logging.ERROR)

def extract_company_info(text):
    """Extract company information from text"""
    
    # Define what we're looking for with examples
    examples = [
        data.ExampleData(
            text="Tesla Inc. reported $96B revenue with 1.8M vehicles delivered",
            extractions=[
                data.Extraction(extraction_class="company", extraction_text="Tesla Inc."),
                data.Extraction(extraction_class="revenue", extraction_text="$96B"),
                data.Extraction(extraction_class="metric", extraction_text="1.8M vehicles delivered")
            ]
        )
    ]
    
    # Extract information
    result = lx.extract(
        text_or_documents=text,
        prompt_description="Extract company name, revenue, and key metrics",
        examples=examples,
        model_id="gemini-1.5-flash",
        debug=False  # Disable debug output
    )
    
    # Display results
    print("\nExtracted Information:")
    print("-" * 40)
    for extraction in result.extractions:
        print(f"  {extraction.extraction_class}: {extraction.extraction_text}")
    
    return result

def extract_contact_details(text):
    """Extract contact information"""
    
    examples = [
        data.ExampleData(
            text="Contact Bob at bob@email.com or 555-0100",
            extractions=[
                data.Extraction(extraction_class="name", extraction_text="Bob"),
                data.Extraction(extraction_class="email", extraction_text="bob@email.com"),
                data.Extraction(extraction_class="phone", extraction_text="555-0100")
            ]
        )
    ]
    
    result = lx.extract(
        text_or_documents=text,
        prompt_description="Extract names, emails, and phone numbers",
        examples=examples,
        model_id="gemini-1.5-flash",
        debug=False
    )
    
    print("\nContact Information:")
    print("-" * 40)
    for extraction in result.extractions:
        print(f"  {extraction.extraction_class}: {extraction.extraction_text}")
    
    return result

def extract_dates_and_events(text):
    """Extract dates and associated events"""
    
    examples = [
        data.ExampleData(
            text="The meeting is on March 15th to discuss Q1 results",
            extractions=[
                data.Extraction(extraction_class="date", extraction_text="March 15th"),
                data.Extraction(extraction_class="event", extraction_text="discuss Q1 results")
            ]
        )
    ]
    
    result = lx.extract(
        text_or_documents=text,
        prompt_description="Extract dates and their associated events",
        examples=examples,
        model_id="gemini-1.5-flash",
        debug=False
    )
    
    print("\nDates and Events:")
    print("-" * 40)
    for extraction in result.extractions:
        print(f"  {extraction.extraction_class}: {extraction.extraction_text}")
    
    return result

def main():
    """Run simple demonstrations"""
    
    print("="*60)
    print("LANGEXTRACT SIMPLE DEMO")
    print("="*60)
    
    # Example 1: Company Information
    print("\n[EXAMPLE 1] Company Information")
    company_text = """
    Apple Inc. announced record-breaking Q4 2023 results with revenue 
    reaching $119.6 billion, up 2% year over year. The company sold 
    over 80 million iPhones during the quarter.
    """
    extract_company_info(company_text)
    
    # Example 2: Contact Details
    print("\n[EXAMPLE 2] Contact Details")
    contact_text = """
    For more information, please contact Jennifer Smith at 
    jennifer.smith@techcorp.com or call her at 415-555-9876.
    You can also reach our support team at support@techcorp.com.
    """
    extract_contact_details(contact_text)
    
    # Example 3: Dates and Events
    print("\n[EXAMPLE 3] Dates and Events")
    event_text = """
    The product launch is scheduled for April 10th, followed by 
    a press conference on April 12th. The earnings call will be 
    held on May 5th to discuss quarterly results.
    """
    extract_dates_and_events(event_text)
    
    print("\n" + "="*60)
    print("HOW TO USE IN YOUR CODE:")
    print("="*60)
    print("""
1. Import LangExtract:
   import langextract as lx
   from langextract import data

2. Create examples of what you want to extract:
   examples = [
       data.ExampleData(
           text="sample text",
           extractions=[
               data.Extraction(
                   extraction_class="category",
                   extraction_text="value"
               )
           ]
       )
   ]

3. Extract from your text:
   result = lx.extract(
       text_or_documents="your text",
       prompt_description="what to extract",
       examples=examples,
       model_id="gemini-1.5-flash"
   )

4. Access the results:
   for extraction in result.extractions:
       print(f"{extraction.extraction_class}: {extraction.extraction_text}")
    """)

if __name__ == "__main__":
    main()