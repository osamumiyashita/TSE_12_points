#!/usr/bin/env python3
"""
Quick Start: Using ChatGPT API in Your Project
Simple examples to get started immediately
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# Initialize the OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# 1. SIMPLE CHAT - Get a response from ChatGPT
def simple_chat_example():
    """Most basic example - send a message and get a response"""

    response = client.chat.completions.create(
        model="gpt-4",  # or "gpt-3.5-turbo" for faster/cheaper
        messages=[
            {"role": "user", "content": "What is the P/E ratio and why is it important?"}
        ]
    )

    print("ChatGPT Response:")
    print(response.choices[0].message.content)


# 2. CHAT WITH CONTEXT - Set a system role
def chat_with_context():
    """Chat with a specific role/context"""

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a financial analyst expert."},
            {"role": "user", "content": "Analyze the pros and cons of value investing."}
        ],
        temperature=0.7  # Control creativity (0=focused, 2=creative)
    )

    print("Financial Expert Response:")
    print(response.choices[0].message.content)


# 3. CODE GENERATION - Generate Python code
def generate_code():
    """Generate code based on requirements"""

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a Python expert. Return only code without explanations."},
            {"role": "user", "content": "Create a function to calculate compound annual growth rate (CAGR)"}
        ],
        temperature=0.3  # Lower temperature for more consistent code
    )

    print("Generated Code:")
    print(response.choices[0].message.content)


# 4. ANALYZE DATA - Analyze financial data
def analyze_financial_data():
    """Analyze financial metrics"""

    data = """
    Company: TechCorp
    Revenue: $10M (2021), $15M (2022), $22M (2023)
    Net Income: $1M (2021), $2M (2022), $4M (2023)
    Stock Price: $50 (2021), $75 (2022), $95 (2023)
    """

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a financial analyst."},
            {"role": "user", "content": f"Analyze this financial data and provide key insights:\n{data}"}
        ]
    )

    print("Financial Analysis:")
    print(response.choices[0].message.content)


# 5. MULTI-TURN CONVERSATION - Continue a conversation
def conversation_example():
    """Have a back-and-forth conversation"""

    messages = [
        {"role": "system", "content": "You are a helpful investment advisor."}
    ]

    # First question
    messages.append({"role": "user", "content": "Should I invest in index funds?"})

    response1 = client.chat.completions.create(
        model="gpt-4",
        messages=messages
    )

    print("Q1: Should I invest in index funds?")
    print("A1:", response1.choices[0].message.content)

    # Add the response to conversation history
    messages.append({"role": "assistant", "content": response1.choices[0].message.content})

    # Follow-up question
    messages.append({"role": "user", "content": "What about ETFs vs mutual funds?"})

    response2 = client.chat.completions.create(
        model="gpt-4",
        messages=messages
    )

    print("\nQ2: What about ETFs vs mutual funds?")
    print("A2:", response2.choices[0].message.content)


# 6. STREAMING RESPONSE - Get response in real-time
def streaming_example():
    """Stream the response as it's generated"""

    print("Streaming Response (watch it appear):")

    stream = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "user", "content": "Explain the efficient market hypothesis in 3 sentences."}
        ],
        stream=True
    )

    for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print("\n")  # New line after streaming


# Main function to run examples
def main():
    """Run all examples"""

    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OpenAI API key not found!")
        print("\nTo fix this:")
        print("1. Create a .env file in this directory")
        print("2. Add this line: OPENAI_API_KEY=your_api_key_here")
        print("3. Get your API key from: https://platform.openai.com/api-keys")
        return

    print("=" * 60)
    print("ChatGPT API Quick Start Examples")
    print("=" * 60)

    try:
        print("\n1. SIMPLE CHAT")
        print("-" * 40)
        simple_chat_example()

        print("\n2. CHAT WITH CONTEXT")
        print("-" * 40)
        chat_with_context()

        print("\n3. CODE GENERATION")
        print("-" * 40)
        generate_code()

        print("\n4. FINANCIAL ANALYSIS")
        print("-" * 40)
        analyze_financial_data()

        print("\n5. CONVERSATION")
        print("-" * 40)
        conversation_example()

        print("\n6. STREAMING")
        print("-" * 40)
        streaming_example()

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)

        print("\nNEXT STEPS:")
        print("1. Try modifying these examples for your needs")
        print("2. Check chatgpt_usage_example.py for advanced features")
        print("3. Use mcp_chatgpt_server.py for MCP integration")

    except Exception as e:
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("1. Check your API key is valid")
        print("2. Ensure you have API credits")
        print("3. Check your internet connection")


if __name__ == "__main__":
    main()