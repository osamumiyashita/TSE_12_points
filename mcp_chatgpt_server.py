#!/usr/bin/env python3
"""
MCP Server for ChatGPT Integration
This server implements the Model Context Protocol to work with ChatGPT/OpenAI models
"""

import asyncio
import json
import logging
import sys
from typing import Any, Dict, List, Optional
from datetime import datetime
import os

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types

# OpenAI integration
try:
    import openai
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logging.warning("OpenAI library not installed. Install with: pip install openai")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ChatGPTMCPServer:
    """MCP Server for ChatGPT integration"""
    
    def __init__(self):
        self.server = Server("chatgpt-mcp-server")
        self.openai_client = None
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        
        # Initialize OpenAI client if available
        if OPENAI_AVAILABLE and self.api_key:
            self.openai_client = AsyncOpenAI(api_key=self.api_key)
        
        # Register handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all MCP handlers"""
        
        @self.server.list_resources()
        async def handle_list_resources() -> list[types.Resource]:
            """List available resources"""
            return [
                types.Resource(
                    uri="chatgpt://models",
                    name="Available Models",
                    description="List of available ChatGPT/OpenAI models",
                    mimeType="application/json",
                ),
                types.Resource(
                    uri="chatgpt://config",
                    name="Configuration",
                    description="Current ChatGPT configuration",
                    mimeType="application/json",
                ),
                types.Resource(
                    uri="chatgpt://capabilities",
                    name="Capabilities",
                    description="Server capabilities and features",
                    mimeType="application/json",
                ),
            ]
        
        @self.server.read_resource()
        async def handle_read_resource(uri: str) -> str:
            """Read a specific resource"""
            if uri == "chatgpt://models":
                models = [
                    "gpt-4",
                    "gpt-4-turbo",
                    "gpt-3.5-turbo",
                    "gpt-4o",
                    "gpt-4o-mini"
                ]
                return json.dumps({
                    "models": models,
                    "current": self.model,
                    "timestamp": datetime.now().isoformat()
                }, indent=2)
            
            elif uri == "chatgpt://config":
                return json.dumps({
                    "api_key_set": bool(self.api_key),
                    "model": self.model,
                    "openai_available": OPENAI_AVAILABLE,
                    "client_initialized": self.openai_client is not None,
                    "timestamp": datetime.now().isoformat()
                }, indent=2)
            
            elif uri == "chatgpt://capabilities":
                return json.dumps({
                    "features": [
                        "chat_completion",
                        "streaming",
                        "function_calling",
                        "embeddings",
                        "moderation",
                        "model_listing"
                    ],
                    "version": "1.0.0",
                    "timestamp": datetime.now().isoformat()
                }, indent=2)
            
            else:
                raise ValueError(f"Unknown resource: {uri}")
        
        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            """List available tools"""
            return [
                types.Tool(
                    name="chat_completion",
                    description="Send a message to ChatGPT and get a response",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "The message to send to ChatGPT"
                            },
                            "system_prompt": {
                                "type": "string",
                                "description": "Optional system prompt to set context"
                            },
                            "temperature": {
                                "type": "number",
                                "description": "Temperature for response generation (0-2)",
                                "minimum": 0,
                                "maximum": 2
                            },
                            "max_tokens": {
                                "type": "integer",
                                "description": "Maximum tokens in response"
                            }
                        },
                        "required": ["message"]
                    }
                ),
                types.Tool(
                    name="analyze_code",
                    description="Analyze code using ChatGPT",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "code": {
                                "type": "string",
                                "description": "The code to analyze"
                            },
                            "language": {
                                "type": "string",
                                "description": "Programming language of the code"
                            },
                            "analysis_type": {
                                "type": "string",
                                "enum": ["review", "optimize", "explain", "debug", "security"],
                                "description": "Type of analysis to perform"
                            }
                        },
                        "required": ["code", "analysis_type"]
                    }
                ),
                types.Tool(
                    name="generate_code",
                    description="Generate code based on requirements",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "requirements": {
                                "type": "string",
                                "description": "Description of what the code should do"
                            },
                            "language": {
                                "type": "string",
                                "description": "Programming language to generate"
                            },
                            "style": {
                                "type": "string",
                                "enum": ["concise", "verbose", "documented", "production"],
                                "description": "Code style preference"
                            }
                        },
                        "required": ["requirements", "language"]
                    }
                ),
                types.Tool(
                    name="translate_text",
                    description="Translate text between languages",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to translate"
                            },
                            "source_language": {
                                "type": "string",
                                "description": "Source language (or 'auto' for detection)"
                            },
                            "target_language": {
                                "type": "string",
                                "description": "Target language"
                            }
                        },
                        "required": ["text", "target_language"]
                    }
                ),
                types.Tool(
                    name="summarize",
                    description="Summarize long text",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to summarize"
                            },
                            "style": {
                                "type": "string",
                                "enum": ["brief", "detailed", "bullet_points", "executive"],
                                "description": "Summary style"
                            },
                            "max_length": {
                                "type": "integer",
                                "description": "Maximum length of summary in words"
                            }
                        },
                        "required": ["text"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(
            name: str, 
            arguments: Optional[Dict[str, Any]] = None
        ) -> list[types.TextContent]:
            """Handle tool calls"""
            
            if not self.openai_client:
                return [types.TextContent(
                    type="text",
                    text="Error: OpenAI client not initialized. Please set OPENAI_API_KEY environment variable."
                )]
            
            try:
                if name == "chat_completion":
                    response = await self._chat_completion(arguments)
                
                elif name == "analyze_code":
                    response = await self._analyze_code(arguments)
                
                elif name == "generate_code":
                    response = await self._generate_code(arguments)
                
                elif name == "translate_text":
                    response = await self._translate_text(arguments)
                
                elif name == "summarize":
                    response = await self._summarize_text(arguments)
                
                else:
                    response = f"Unknown tool: {name}"
                
                return [types.TextContent(type="text", text=response)]
                
            except Exception as e:
                logger.error(f"Error calling tool {name}: {e}")
                return [types.TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]
    
    async def _chat_completion(self, args: Dict[str, Any]) -> str:
        """Handle chat completion requests"""
        message = args.get("message", "")
        system_prompt = args.get("system_prompt", "You are a helpful assistant.")
        temperature = args.get("temperature", 0.7)
        max_tokens = args.get("max_tokens", 1000)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ]
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    async def _analyze_code(self, args: Dict[str, Any]) -> str:
        """Analyze code using ChatGPT"""
        code = args.get("code", "")
        language = args.get("language", "unknown")
        analysis_type = args.get("analysis_type", "review")
        
        prompts = {
            "review": f"Review this {language} code and provide feedback on quality, best practices, and potential improvements:\n\n{code}",
            "optimize": f"Optimize this {language} code for better performance and efficiency:\n\n{code}",
            "explain": f"Explain what this {language} code does in detail:\n\n{code}",
            "debug": f"Debug this {language} code and identify any issues or bugs:\n\n{code}",
            "security": f"Perform a security analysis on this {language} code and identify vulnerabilities:\n\n{code}"
        }
        
        prompt = prompts.get(analysis_type, prompts["review"])
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert code analyst and software engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    async def _generate_code(self, args: Dict[str, Any]) -> str:
        """Generate code based on requirements"""
        requirements = args.get("requirements", "")
        language = args.get("language", "python")
        style = args.get("style", "documented")
        
        style_instructions = {
            "concise": "Write concise, minimal code without comments.",
            "verbose": "Write detailed code with descriptive variable names.",
            "documented": "Write well-documented code with comments explaining the logic.",
            "production": "Write production-ready code with error handling and best practices."
        }
        
        prompt = f"""Generate {language} code with the following requirements:
{requirements}

Style: {style_instructions.get(style, style_instructions['documented'])}
"""
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": f"You are an expert {language} programmer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    async def _translate_text(self, args: Dict[str, Any]) -> str:
        """Translate text between languages"""
        text = args.get("text", "")
        source_lang = args.get("source_language", "auto")
        target_lang = args.get("target_language", "english")
        
        prompt = f"Translate the following text from {source_lang} to {target_lang}:\n\n{text}"
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a professional translator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    async def _summarize_text(self, args: Dict[str, Any]) -> str:
        """Summarize text"""
        text = args.get("text", "")
        style = args.get("style", "brief")
        max_length = args.get("max_length", 200)
        
        style_instructions = {
            "brief": f"Provide a brief summary in {max_length} words or less.",
            "detailed": f"Provide a detailed summary covering all key points.",
            "bullet_points": f"Provide a summary in bullet points.",
            "executive": f"Provide an executive summary suitable for business stakeholders."
        }
        
        prompt = f"""{style_instructions.get(style, style_instructions['brief'])}

Text to summarize:
{text}"""
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert at summarizing complex information."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    async def run(self):
        """Run the MCP server"""
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="chatgpt-mcp-server",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )


async def main():
    """Main entry point"""
    logger.info("Starting ChatGPT MCP Server...")
    
    server = ChatGPTMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())