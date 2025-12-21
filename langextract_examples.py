#!/usr/bin/env python3
"""
Practical LangExtract Examples for Business Use
"""
import langextract as lx
from langextract import data
from dotenv import load_dotenv
import os
import json
from typing import List, Dict

# Load environment
load_dotenv()

class BusinessExtractor:
    """Extract business information from various sources"""
    
    def __init__(self, model_id="gemini-1.5-flash"):
        self.model_id = model_id
        self.api_key = os.getenv('LANGEXTRACT_API_KEY') or os.getenv('GOOGLE_API_KEY')
    
    def extract_financial_data(self, text: str) -> Dict:
        """Extract financial metrics from text"""
        
        examples = [
            data.ExampleData(
                text="In Q3 2023, revenue grew 15% YoY to $2.5B with EBITDA margin of 22%",
                extractions=[
                    data.Extraction(extraction_class="period", extraction_text="Q3 2023"),
                    data.Extraction(extraction_class="metric", extraction_text="revenue"),
                    data.Extraction(extraction_class="growth", extraction_text="15% YoY"),
                    data.Extraction(extraction_class="value", extraction_text="$2.5B"),
                    data.Extraction(extraction_class="metric", extraction_text="EBITDA margin"),
                    data.Extraction(extraction_class="value", extraction_text="22%")
                ]
            )
        ]
        
        result = lx.extract(
            text_or_documents=text,
            prompt_description="Extract financial periods, metrics, growth rates, and values",
            examples=examples,
            model_id=self.model_id,
            api_key=self.api_key,
            temperature=0.1  # Low temperature for accuracy
        )
        
        # Organize results
        financial_data = {
            "periods": [],
            "metrics": []
        }
        
        current_metric = {}
        for extraction in result.extractions:
            if extraction.extraction_class == "period":
                financial_data["periods"].append(extraction.extraction_text)
            elif extraction.extraction_class == "metric":
                if current_metric:
                    financial_data["metrics"].append(current_metric)
                current_metric = {"name": extraction.extraction_text}
            elif extraction.extraction_class in ["growth", "value"]:
                current_metric[extraction.extraction_class] = extraction.extraction_text
        
        if current_metric:
            financial_data["metrics"].append(current_metric)
        
        return financial_data
    
    def extract_contact_info(self, text: str) -> Dict:
        """Extract contact information from text"""
        
        examples = [
            data.ExampleData(
                text="Contact John Smith at john@example.com or call 555-1234",
                extractions=[
                    data.Extraction(extraction_class="name", extraction_text="John Smith"),
                    data.Extraction(extraction_class="email", extraction_text="john@example.com"),
                    data.Extraction(extraction_class="phone", extraction_text="555-1234")
                ]
            )
        ]
        
        result = lx.extract(
            text_or_documents=text,
            prompt_description="Extract names, email addresses, and phone numbers",
            examples=examples,
            model_id=self.model_id,
            api_key=self.api_key
        )
        
        contact_info = {}
        for extraction in result.extractions:
            contact_info[extraction.extraction_class] = extraction.extraction_text
        
        return contact_info
    
    def extract_product_specs(self, text: str) -> List[Dict]:
        """Extract product specifications"""
        
        examples = [
            data.ExampleData(
                text="The laptop has 16GB RAM, 512GB SSD, Intel i7 processor, and 15.6 inch display",
                extractions=[
                    data.Extraction(extraction_class="spec_name", extraction_text="RAM"),
                    data.Extraction(extraction_class="spec_value", extraction_text="16GB"),
                    data.Extraction(extraction_class="spec_name", extraction_text="Storage"),
                    data.Extraction(extraction_class="spec_value", extraction_text="512GB SSD"),
                    data.Extraction(extraction_class="spec_name", extraction_text="Processor"),
                    data.Extraction(extraction_class="spec_value", extraction_text="Intel i7"),
                    data.Extraction(extraction_class="spec_name", extraction_text="Display"),
                    data.Extraction(extraction_class="spec_value", extraction_text="15.6 inch")
                ]
            )
        ]
        
        result = lx.extract(
            text_or_documents=text,
            prompt_description="Extract product specification names and their values",
            examples=examples,
            model_id=self.model_id,
            api_key=self.api_key
        )
        
        specs = []
        current_spec = {}
        
        for extraction in result.extractions:
            if extraction.extraction_class == "spec_name":
                if current_spec:
                    specs.append(current_spec)
                current_spec = {"name": extraction.extraction_text}
            elif extraction.extraction_class == "spec_value":
                current_spec["value"] = extraction.extraction_text
        
        if current_spec:
            specs.append(current_spec)
        
        return specs
    
    def extract_meeting_notes(self, text: str) -> Dict:
        """Extract action items and decisions from meeting notes"""
        
        examples = [
            data.ExampleData(
                text="Action: John will review the proposal by Friday. Decision: Budget approved for Q4.",
                extractions=[
                    data.Extraction(extraction_class="action_owner", extraction_text="John"),
                    data.Extraction(extraction_class="action_item", extraction_text="review the proposal"),
                    data.Extraction(extraction_class="action_deadline", extraction_text="Friday"),
                    data.Extraction(extraction_class="decision", extraction_text="Budget approved for Q4")
                ]
            )
        ]
        
        result = lx.extract(
            text_or_documents=text,
            prompt_description="Extract action items with owners and deadlines, and key decisions",
            examples=examples,
            model_id=self.model_id,
            api_key=self.api_key
        )
        
        meeting_data = {
            "actions": [],
            "decisions": []
        }
        
        current_action = {}
        for extraction in result.extractions:
            if extraction.extraction_class == "action_owner":
                if current_action:
                    meeting_data["actions"].append(current_action)
                current_action = {"owner": extraction.extraction_text}
            elif extraction.extraction_class == "action_item":
                current_action["item"] = extraction.extraction_text
            elif extraction.extraction_class == "action_deadline":
                current_action["deadline"] = extraction.extraction_text
            elif extraction.extraction_class == "decision":
                meeting_data["decisions"].append(extraction.extraction_text)
        
        if current_action:
            meeting_data["actions"].append(current_action)
        
        return meeting_data

# Example usage
def demo():
    """Demonstrate the extractor"""
    
    extractor = BusinessExtractor()
    
    # Test 1: Financial Data
    print("="*60)
    print("TEST 1: Financial Data Extraction")
    print("="*60)
    
    financial_text = """
    Apple reported stellar Q4 2023 results with revenue increasing 12% year-over-year 
    to $89.5 billion. The company's gross margin improved to 45.2%, while operating 
    expenses were kept at $13.4 billion. iPhone revenue grew 8% to $43.8 billion.
    """
    
    financial_data = extractor.extract_financial_data(financial_text)
    print(json.dumps(financial_data, indent=2))
    
    # Test 2: Contact Information
    print("\n" + "="*60)
    print("TEST 2: Contact Information Extraction")
    print("="*60)
    
    contact_text = """
    For inquiries, please reach out to Sarah Johnson at sarah.j@techcorp.com 
    or call her directly at 415-555-0123. Alternatively, you can contact 
    our support team at support@techcorp.com.
    """
    
    contact_info = extractor.extract_contact_info(contact_text)
    print(json.dumps(contact_info, indent=2))
    
    # Test 3: Product Specifications
    print("\n" + "="*60)
    print("TEST 3: Product Specifications Extraction")
    print("="*60)
    
    product_text = """
    The new MacBook Pro features the M3 Pro chip with 12-core CPU and 18-core GPU, 
    18GB unified memory, 512GB SSD storage, and a stunning 14.2-inch Liquid Retina 
    XDR display with 3024x1964 resolution.
    """
    
    specs = extractor.extract_product_specs(product_text)
    print(json.dumps(specs, indent=2))
    
    # Test 4: Meeting Notes
    print("\n" + "="*60)
    print("TEST 4: Meeting Notes Extraction")
    print("="*60)
    
    meeting_text = """
    Meeting Summary:
    - Sarah will prepare the quarterly report by next Monday
    - Decision: Approved $50K budget for marketing campaign
    - Mike to schedule follow-up meetings with all stakeholders by end of week
    - Decision: New product launch moved to Q2 2024
    - Lisa will conduct user research and present findings on March 15th
    """
    
    meeting_data = extractor.extract_meeting_notes(meeting_text)
    print(json.dumps(meeting_data, indent=2))

if __name__ == "__main__":
    print("LangExtract Business Examples")
    print("="*60)
    demo()
    print("\n[COMPLETE] All examples finished!")