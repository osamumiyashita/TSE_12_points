#!/usr/bin/env python3
"""
Example usage of the Multi-AI MCP Server
Shows how Claude, Gemini, and ChatGPT can work together
"""

import asyncio
import json
from mcp import ClientSession, StdioClientParameters
from mcp.client.stdio import stdio_client

async def example_1_simple_query():
    """Example 1: Query different AIs for specific tasks"""
    print("\n=== Example 1: Simple AI Queries ===\n")
    
    async with stdio_client(
        StdioClientParameters(command="python", args=["mcp_multi_ai_server.py"])
    ) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            
            # Query Claude for code
            print("1. Asking Claude to write code:")
            result = await session.call_tool(
                "query_ai",
                {
                    "ai": "claude",
                    "prompt": "Write a Python function to calculate fibonacci numbers",
                    "task_type": "code_generation"
                }
            )
            print(json.loads(result[0].text)["response"][:500] + "...")
            
            # Query Gemini for creative writing
            print("\n2. Asking Gemini for creative content:")
            result = await session.call_tool(
                "query_ai",
                {
                    "ai": "gemini",
                    "prompt": "Write a haiku about programming",
                    "task_type": "creative_writing"
                }
            )
            print(json.loads(result[0].text)["response"])
            
            # Query OpenAI for data analysis
            print("\n3. Asking OpenAI for data analysis:")
            result = await session.call_tool(
                "query_ai",
                {
                    "ai": "openai",
                    "prompt": "What are the key metrics for analyzing stock performance?",
                    "task_type": "data_analysis"
                }
            )
            print(json.loads(result[0].text)["response"][:500] + "...")

async def example_2_collaborative_project():
    """Example 2: Multiple AIs working together on a project"""
    print("\n=== Example 2: Collaborative Project ===\n")
    print("Building a web scraper with help from all three AIs\n")
    
    async with stdio_client(
        StdioClientParameters(command="python", args=["mcp_multi_ai_server.py"])
    ) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool(
                "collaborative_analysis",
                {
                    "task": "Build a complete web scraper for financial data",
                    "steps": [
                        {
                            "description": "Design the architecture and write the main scraping code",
                            "ai": "claude",
                            "type": "code_generation"
                        },
                        {
                            "description": "Analyze what financial metrics to extract and how to process them",
                            "ai": "openai",
                            "type": "data_analysis"
                        },
                        {
                            "description": "Write user documentation and usage examples",
                            "ai": "gemini",
                            "type": "creative_writing"
                        },
                        {
                            "description": "Review the code for bugs and suggest improvements",
                            "ai": "claude",
                            "type": "code_review"
                        }
                    ]
                }
            )
            
            result_data = json.loads(result[0].text)
            for step in result_data["steps"]:
                print(f"Step {step['step_number']}: {step['description']}")
                print(f"AI Used: {step['ai_used']}")
                print(f"Result: {step['result'][:300]}...\n")
            
            print("Final Summary:")
            print(result_data.get("final_output", "No summary available"))

async def example_3_compare_responses():
    """Example 3: Compare responses from different AIs"""
    print("\n=== Example 3: Comparing AI Responses ===\n")
    print("Question: What's the best approach to optimize database queries?\n")
    
    async with stdio_client(
        StdioClientParameters(command="python", args=["mcp_multi_ai_server.py"])
    ) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool(
                "compare_ai_responses",
                {
                    "prompt": "What are the top 3 techniques to optimize SQL database queries? Be concise.",
                    "ais": ["claude", "gemini", "openai"]
                }
            )
            
            responses = json.loads(result[0].text)
            for ai, response in responses.items():
                print(f"=== {ai.upper()} ===")
                print(response[:500])
                print("\n" + "-"*50 + "\n")

async def example_4_context_sharing():
    """Example 4: Share context between AI interactions"""
    print("\n=== Example 4: Context Sharing ===\n")
    print("Building a financial analysis system with shared context\n")
    
    async with stdio_client(
        StdioClientParameters(command="python", args=["mcp_multi_ai_server.py"])
    ) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Set project context
            await session.call_tool(
                "share_context",
                {
                    "key": "project_requirements",
                    "value": "Build a system to analyze Japanese company financial reports from EDINET",
                    "operation": "set"
                }
            )
            
            # Add technical requirements
            await session.call_tool(
                "share_context",
                {
                    "key": "tech_stack",
                    "value": "Python, PostgreSQL, pandas, Docker",
                    "operation": "set"
                }
            )
            
            # Now each AI can access this shared context
            print("Shared context set. Now querying AIs with context awareness...")
            
            # Claude writes the code with context
            result = await session.call_tool(
                "query_ai",
                {
                    "ai": "claude",
                    "prompt": "Based on the project requirements in our shared context, write the main data extraction function",
                    "task_type": "code_generation"
                }
            )
            print("Claude's code (with context):")
            print(json.loads(result[0].text)["response"][:500] + "...")

async def example_5_real_world_workflow():
    """Example 5: Real-world workflow for your ranking project"""
    print("\n=== Example 5: Real-World Financial Analysis Workflow ===\n")
    
    async with stdio_client(
        StdioClientParameters(command="python", args=["mcp_multi_ai_server.py"])
    ) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool(
                "collaborative_analysis",
                {
                    "task": "Analyze and improve the company ranking system",
                    "steps": [
                        {
                            "description": "Review the current ROIC calculation method and suggest improvements",
                            "ai": "openai",
                            "type": "data_analysis"
                        },
                        {
                            "description": "Write optimized Python code for the new calculation method",
                            "ai": "claude",
                            "type": "code_generation"
                        },
                        {
                            "description": "Create a visual explanation of the ranking methodology for stakeholders",
                            "ai": "gemini",
                            "type": "creative_writing"
                        },
                        {
                            "description": "Validate the mathematical correctness of the approach",
                            "ai": "openai",
                            "type": "math"
                        },
                        {
                            "description": "Generate unit tests for the ranking algorithm",
                            "ai": "claude",
                            "type": "code_generation"
                        }
                    ]
                }
            )
            
            result_data = json.loads(result[0].text)
            print(f"Task: {result_data['task']}\n")
            
            for step in result_data["steps"]:
                print(f"✓ Step {step['step_number']}: {step['description']}")
                print(f"  Handled by: {step['ai_used']}")
                print()
            
            print("\nWorkflow completed successfully!")

async def main():
    """Run all examples"""
    print("=" * 60)
    print("MULTI-AI MCP SERVER EXAMPLES")
    print("Demonstrating Claude, Gemini, and ChatGPT working together")
    print("=" * 60)
    
    # Run examples
    await example_1_simple_query()
    await example_2_collaborative_project()
    await example_3_compare_responses()
    await example_4_context_sharing()
    await example_5_real_world_workflow()
    
    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)

if __name__ == "__main__":
    # Make sure you have set these environment variables:
    # - ANTHROPIC_API_KEY
    # - GOOGLE_API_KEY  
    # - OPENAI_API_KEY
    
    asyncio.run(main())