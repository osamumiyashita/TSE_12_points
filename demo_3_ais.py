#!/usr/bin/env python3
"""Demo: All 3 AIs working together on your financial project!"""

import asyncio
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def demo_all_three():
    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()
    
    print("=" * 60)
    print("DEMO: 3 AIs WORKING ON YOUR FINANCIAL PROJECT")
    print("=" * 60)
    
    # 1. Ask ChatGPT to analyze financial metrics
    print("\n1. ChatGPT analyzing financial metrics...")
    result = await coordinator.delegate_task(
        {
            "prompt": "What are the 3 most important metrics for ranking Japanese companies? Be concise.",
            "type": "data_analysis"
        },
        preferred_ai="openai"
    )
    analysis = result['response']
    print("ChatGPT says:")
    print(analysis[:300])
    
    # 2. Ask Claude to write Python code based on ChatGPT's analysis
    print("\n" + "-" * 60)
    print("2. Claude writing Python code based on the analysis...")
    result = await coordinator.delegate_task(
        {
            "prompt": f"Based on this analysis: '{analysis[:200]}', write a simple Python function to calculate company ranking score",
            "type": "code_generation"
        },
        preferred_ai="claude"
    )
    code = result['response']
    print("Claude's code:")
    print(code[:500])
    
    # 3. Ask Gemini to write documentation
    print("\n" + "-" * 60)
    print("3. Gemini creating documentation...")
    result = await coordinator.delegate_task(
        {
            "prompt": "Write a brief user guide for a company ranking system that uses ROIC, ROE, and revenue growth. Make it simple.",
            "type": "creative_writing"
        },
        preferred_ai="gemini"
    )
    docs = result['response']
    print("Gemini's documentation:")
    print(docs[:400])
    
    print("\n" + "=" * 60)
    print("COLLABORATIVE TASK: Building Complete Solution")
    print("=" * 60)
    
    # All 3 working together on one task
    result = await coordinator.collaborative_task(
        task_description="Create a company analysis tool for EDINET data",
        steps=[
            {
                "description": "Identify key financial metrics to extract from EDINET reports",
                "ai": "openai",
                "type": "data_analysis"
            },
            {
                "description": "Write Python code to extract and calculate these metrics",
                "ai": "claude",
                "type": "code_generation"
            },
            {
                "description": "Create user documentation in both English and Japanese",
                "ai": "gemini",
                "type": "creative_writing"
            }
        ]
    )
    
    print("\nCollaborative Results:")
    for step in result["steps"]:
        print(f"\nStep {step['step_number']}: {step['description']}")
        print(f"Handled by: {step['ai_used'].upper()}")
        print(f"Output preview: {step['result'][:150]}...")
    
    print("\n" + "=" * 60)
    print("SUCCESS! All 3 AIs worked together!")
    print("=" * 60)
    print("\nWhat we accomplished:")
    print("1. ChatGPT analyzed financial metrics")
    print("2. Claude wrote the Python code")
    print("3. Gemini created documentation")
    print("4. All 3 collaborated on EDINET analysis")
    print("\nYour Multi-AI system is fully operational!")

if __name__ == "__main__":
    print("Starting demo...")
    asyncio.run(demo_all_three())