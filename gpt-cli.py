#!/usr/bin/env python3
"""
GPT CLI - Advanced command line interface for GPT-4/5
Interactive and single-query modes
"""

import sys
import os
import argparse
import json
from dotenv import load_dotenv
from openai import OpenAI
import readline  # For better input handling

load_dotenv()

class GPTCLI:
    """Command Line Interface for GPT models"""

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.conversation = []
        self.model = "gpt-4o"

    def chat(self, message, model=None, system=None, stream=False):
        """Send a message to GPT"""

        if model:
            self.model = model

        messages = []
        if system:
            messages.append({"role": "system", "content": system})

        # Add conversation history for interactive mode
        messages.extend(self.conversation)
        messages.append({"role": "user", "content": message})

        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "stream": stream
            }

            # GPT-5 doesn't support temperature
            if not self.model.startswith("gpt-5"):
                kwargs["temperature"] = 0.7

            if stream:
                response = self.client.chat.completions.create(**kwargs)
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        print(content, end="", flush=True)
                        full_response += content
                print()  # New line after streaming
                return full_response
            else:
                response = self.client.chat.completions.create(**kwargs)
                return response.choices[0].message.content

        except Exception as e:
            return f"Error: {e}"

    def interactive_mode(self):
        """Run interactive chat session"""
        print(f"GPT CLI Interactive Mode - Model: {self.model}")
        print("Commands: /exit, /clear, /model <name>, /save, /help")
        print("-" * 50)

        while True:
            try:
                # Get user input
                user_input = input("\nYou> ").strip()

                # Handle commands
                if user_input.lower() == "/exit":
                    print("Goodbye!")
                    break

                elif user_input.lower() == "/clear":
                    self.conversation = []
                    print("Conversation cleared")
                    continue

                elif user_input.lower().startswith("/model"):
                    parts = user_input.split(maxsplit=1)
                    if len(parts) > 1:
                        self.model = parts[1]
                        print(f"Switched to model: {self.model}")
                    else:
                        print(f"Current model: {self.model}")
                    continue

                elif user_input.lower() == "/save":
                    with open("conversation.json", "w") as f:
                        json.dump(self.conversation, f, indent=2)
                    print("Conversation saved to conversation.json")
                    continue

                elif user_input.lower() == "/help":
                    print("Commands:")
                    print("  /exit   - Exit the program")
                    print("  /clear  - Clear conversation history")
                    print("  /model  - Switch model (e.g., /model gpt-5)")
                    print("  /save   - Save conversation to file")
                    print("  /help   - Show this help")
                    continue

                # Regular message
                if user_input:
                    print(f"\n{self.model}> ", end="")
                    response = self.chat(user_input, stream=True)

                    # Add to conversation history
                    self.conversation.append({"role": "user", "content": user_input})
                    self.conversation.append({"role": "assistant", "content": response})

            except KeyboardInterrupt:
                print("\n\nUse /exit to quit")
                continue

            except Exception as e:
                print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="GPT CLI - Command line interface for GPT-4/5")
    parser.add_argument("query", nargs="*", help="Your question or query")
    parser.add_argument("-m", "--model", default="gpt-4o",
                      choices=["gpt-4", "gpt-4o", "gpt-4-turbo", "gpt-5", "gpt-5-mini", "gpt-5.1"],
                      help="GPT model to use")
    parser.add_argument("-i", "--interactive", action="store_true",
                      help="Interactive mode")
    parser.add_argument("-c", "--code", action="store_true",
                      help="Code generation mode")
    parser.add_argument("-s", "--system", help="System prompt")
    parser.add_argument("-S", "--stream", action="store_true",
                      help="Stream the response")

    args = parser.parse_args()

    # Check API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not found in environment")
        print("Add to .env file: OPENAI_API_KEY=your_key_here")
        return 1

    cli = GPTCLI()

    # Interactive mode
    if args.interactive or not args.query:
        cli.model = args.model
        cli.interactive_mode()
        return 0

    # Single query mode
    query = " ".join(args.query)

    # Set system prompt
    system_prompt = args.system
    if args.code:
        system_prompt = "You are an expert programmer. Generate clean, efficient code with comments."

    # Get response
    response = cli.chat(
        query,
        model=args.model,
        system=system_prompt,
        stream=args.stream
    )

    if not args.stream:
        print(response)

    return 0


if __name__ == "__main__":
    sys.exit(main())