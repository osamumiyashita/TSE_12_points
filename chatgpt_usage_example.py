#!/usr/bin/env python3
"""
ChatGPT API Usage Examples for the LSS Ranking Project
This script demonstrates various ways to use ChatGPT/OpenAI API in your project
"""

import os
import asyncio
import json
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
import openai
from openai import OpenAI

# Load environment variables
load_dotenv()

class ChatGPTClient:
    """
    A wrapper class for ChatGPT API interactions
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4"):
        """
        Initialize the ChatGPT client

        Args:
            api_key: OpenAI API key (if not provided, uses environment variable)
            model: Model to use (gpt-4, gpt-3.5-turbo, etc.)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY in .env file")

        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.conversation_history = []

    def chat_completion(
        self,
        message: str,
        system_prompt: str = "You are a helpful AI assistant.",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        """
        Send a message to ChatGPT and get a response

        Args:
            message: User message
            system_prompt: System prompt to set context
            temperature: Creativity level (0-2)
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response

        Returns:
            ChatGPT's response
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ]

        try:
            if stream:
                # Streaming response
                stream = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                )

                full_response = ""
                for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        content = chunk.choices[0].delta.content
                        print(content, end="", flush=True)
                        full_response += content
                print()  # New line after streaming
                return full_response
            else:
                # Regular response
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content

        except Exception as e:
            print(f"Error in chat completion: {e}")
            raise

    def conversation(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        reset: bool = False
    ) -> str:
        """
        Have a continuous conversation with ChatGPT

        Args:
            message: User message
            system_prompt: System prompt (used only at start or reset)
            reset: Whether to reset conversation history

        Returns:
            ChatGPT's response
        """
        if reset or not self.conversation_history:
            self.conversation_history = []
            if system_prompt:
                self.conversation_history.append({
                    "role": "system",
                    "content": system_prompt
                })

        self.conversation_history.append({"role": "user", "content": message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                temperature=0.7
            )

            assistant_message = response.choices[0].message.content
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            return assistant_message

        except Exception as e:
            print(f"Error in conversation: {e}")
            raise

    def analyze_code(
        self,
        code: str,
        language: str = "python",
        analysis_type: str = "review"
    ) -> str:
        """
        Analyze code for various purposes

        Args:
            code: Code to analyze
            language: Programming language
            analysis_type: Type of analysis (review, optimize, explain, debug, security)

        Returns:
            Analysis result
        """
        analysis_prompts = {
            "review": f"Review this {language} code for best practices, potential issues, and improvements:",
            "optimize": f"Optimize this {language} code for performance:",
            "explain": f"Explain what this {language} code does in detail:",
            "debug": f"Debug this {language} code and identify any issues:",
            "security": f"Analyze this {language} code for security vulnerabilities:"
        }

        prompt = analysis_prompts.get(
            analysis_type,
            f"Analyze this {language} code:"
        )

        message = f"{prompt}\n\n```{language}\n{code}\n```"

        return self.chat_completion(
            message,
            system_prompt="You are an expert code reviewer and software engineer.",
            temperature=0.3  # Lower temperature for more focused analysis
        )

    def generate_code(
        self,
        requirements: str,
        language: str = "python",
        style: str = "clean"
    ) -> str:
        """
        Generate code based on requirements

        Args:
            requirements: What the code should do
            language: Programming language
            style: Coding style (clean, documented, production, minimal)

        Returns:
            Generated code
        """
        style_instructions = {
            "clean": "Write clean, readable code with meaningful variable names.",
            "documented": "Write well-documented code with docstrings and comments.",
            "production": "Write production-ready code with error handling and validation.",
            "minimal": "Write minimal, concise code."
        }

        prompt = f"""Generate {language} code with the following requirements:
{requirements}

Style: {style_instructions.get(style, style)}

Please provide only the code without additional explanations."""

        return self.chat_completion(
            prompt,
            system_prompt=f"You are an expert {language} developer.",
            temperature=0.5
        )

    def function_calling_example(self, user_query: str) -> Dict[str, Any]:
        """
        Example of using ChatGPT with function calling

        Args:
            user_query: User's question that might require function calling

        Returns:
            Result including any function calls
        """
        # Define available functions
        functions = [
            {
                "name": "get_stock_price",
                "description": "Get the current stock price for a company",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "Stock ticker symbol (e.g., AAPL, GOOGL)"
                        }
                    },
                    "required": ["symbol"]
                }
            },
            {
                "name": "calculate_financial_ratio",
                "description": "Calculate a financial ratio",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ratio_type": {
                            "type": "string",
                            "enum": ["PE", "PB", "ROE", "ROA"],
                            "description": "Type of financial ratio"
                        },
                        "company": {
                            "type": "string",
                            "description": "Company name or ticker"
                        }
                    },
                    "required": ["ratio_type", "company"]
                }
            }
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a financial analyst assistant."},
                    {"role": "user", "content": user_query}
                ],
                functions=functions,
                function_call="auto"
            )

            message = response.choices[0].message

            # Check if ChatGPT wants to call a function
            if message.function_call:
                function_name = message.function_call.name
                function_args = json.loads(message.function_call.arguments)

                return {
                    "function_called": True,
                    "function_name": function_name,
                    "function_arguments": function_args,
                    "message": f"ChatGPT wants to call {function_name} with args: {function_args}"
                }
            else:
                return {
                    "function_called": False,
                    "message": message.content
                }

        except Exception as e:
            print(f"Error in function calling: {e}")
            raise

    def create_embedding(self, text: str, model: str = "text-embedding-3-small") -> List[float]:
        """
        Create an embedding for text

        Args:
            text: Text to embed
            model: Embedding model to use

        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings.create(
                model=model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error creating embedding: {e}")
            raise

    def compare_texts(self, text1: str, text2: str) -> float:
        """
        Compare similarity between two texts using embeddings

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        import numpy as np

        # Get embeddings
        embedding1 = self.create_embedding(text1)
        embedding2 = self.create_embedding(text2)

        # Calculate cosine similarity
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        similarity = dot_product / (norm1 * norm2)
        return similarity


# Example usage functions
def example_basic_chat():
    """Example: Basic chat interaction"""
    print("=" * 50)
    print("EXAMPLE 1: Basic Chat")
    print("=" * 50)

    client = ChatGPTClient()

    response = client.chat_completion(
        "What are the key factors in fundamental stock analysis?",
        system_prompt="You are a financial expert specializing in stock market analysis.",
        temperature=0.7
    )

    print("Response:", response)
    print()


def example_code_analysis():
    """Example: Code analysis"""
    print("=" * 50)
    print("EXAMPLE 2: Code Analysis")
    print("=" * 50)

    client = ChatGPTClient()

    sample_code = """
def calculate_pe_ratio(price, earnings):
    return price / earnings

def get_stock_metrics(ticker):
    # This is a simplified example
    metrics = {
        'price': 150.0,
        'earnings': 5.0,
        'pe_ratio': calculate_pe_ratio(150.0, 5.0)
    }
    return metrics
"""

    analysis = client.analyze_code(
        sample_code,
        language="python",
        analysis_type="review"
    )

    print("Code Analysis:", analysis)
    print()


def example_code_generation():
    """Example: Code generation"""
    print("=" * 50)
    print("EXAMPLE 3: Code Generation")
    print("=" * 50)

    client = ChatGPTClient()

    requirements = """
Create a function that:
1. Fetches stock data for multiple tickers
2. Calculates moving averages (20-day and 50-day)
3. Returns a summary with buy/sell signals based on MA crossover
"""

    generated_code = client.generate_code(
        requirements,
        language="python",
        style="documented"
    )

    print("Generated Code:")
    print(generated_code)
    print()


def example_conversation():
    """Example: Multi-turn conversation"""
    print("=" * 50)
    print("EXAMPLE 4: Conversation Mode")
    print("=" * 50)

    client = ChatGPTClient()

    # Start conversation
    response1 = client.conversation(
        "I want to analyze Tesla stock. What should I look at?",
        system_prompt="You are a stock market analyst helping with investment decisions.",
        reset=True
    )
    print("Assistant:", response1)
    print()

    # Continue conversation
    response2 = client.conversation(
        "What about the technical indicators?"
    )
    print("Assistant:", response2)
    print()


def example_streaming():
    """Example: Streaming response"""
    print("=" * 50)
    print("EXAMPLE 5: Streaming Response")
    print("=" * 50)

    client = ChatGPTClient()

    print("Streaming response:")
    client.chat_completion(
        "Explain the concept of value investing in 3 paragraphs.",
        temperature=0.7,
        stream=True
    )
    print()


def example_text_comparison():
    """Example: Compare text similarity"""
    print("=" * 50)
    print("EXAMPLE 6: Text Similarity")
    print("=" * 50)

    client = ChatGPTClient()

    text1 = "Tesla is an electric vehicle manufacturer focused on sustainable transportation."
    text2 = "Tesla produces electric cars and promotes clean energy solutions."
    text3 = "Apple is a technology company that designs consumer electronics."

    similarity1_2 = client.compare_texts(text1, text2)
    similarity1_3 = client.compare_texts(text1, text3)

    print(f"Similarity between Tesla descriptions: {similarity1_2:.3f}")
    print(f"Similarity between Tesla and Apple descriptions: {similarity1_3:.3f}")
    print()


async def example_multi_ai_collaboration():
    """Example: Using multiple AIs together via MCP"""
    print("=" * 50)
    print("EXAMPLE 7: Multi-AI Collaboration (via MCP)")
    print("=" * 50)

    # This example shows how you would use the MCP multi-AI server
    # Note: This requires the MCP server to be running

    print("""
To use multi-AI collaboration:

1. Start the MCP multi-AI server:
   python mcp_multi_ai_server.py

2. Configure Claude Desktop to use the server

3. Use the MCP tools in your code:
   - query_ai: Query specific AI (claude, gemini, openai)
   - collaborative_analysis: Multi-step analysis with different AIs
   - compare_ai_responses: Get responses from multiple AIs

Example task breakdown:
- Claude: Code generation and review
- ChatGPT: Data analysis and calculations
- Gemini: Creative writing and summarization
""")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("ChatGPT API Usage Examples for LSS Ranking Project")
    print("=" * 60 + "\n")

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OpenAI API key not found!")
        print("Please set OPENAI_API_KEY in your .env file")
        print("\nExample .env file:")
        print("OPENAI_API_KEY=your_api_key_here")
        return

    try:
        # Run examples
        example_basic_chat()
        example_code_analysis()
        example_code_generation()
        example_conversation()
        example_streaming()
        example_text_comparison()

        # Show multi-AI info
        asyncio.run(example_multi_ai_collaboration())

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError running examples: {e}")
        print("Make sure your OpenAI API key is valid and you have sufficient credits.")


if __name__ == "__main__":
    main()