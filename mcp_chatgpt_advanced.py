#!/usr/bin/env python3
"""
Advanced MCP Server for ChatGPT with Extended Features
Includes function calling, embeddings, and advanced AI capabilities
"""

import asyncio
import json
import logging
import sys
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
import os
from dataclasses import dataclass
from enum import Enum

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

# Additional libraries
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelType(Enum):
    """Available model types"""
    GPT4 = "gpt-4"
    GPT4_TURBO = "gpt-4-turbo"
    GPT35_TURBO = "gpt-3.5-turbo"
    GPT4O = "gpt-4o"
    GPT4O_MINI = "gpt-4o-mini"


@dataclass
class ConversationContext:
    """Store conversation context"""
    messages: List[Dict[str, str]]
    system_prompt: str
    model: str
    temperature: float
    max_tokens: int


class AdvancedChatGPTServer:
    """Advanced MCP Server with ChatGPT integration"""
    
    def __init__(self):
        self.server = Server("chatgpt-advanced-mcp")
        self.openai_client = None
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", ModelType.GPT4.value)
        
        # Conversation storage
        self.conversations: Dict[str, ConversationContext] = {}
        
        # Initialize OpenAI
        if OPENAI_AVAILABLE and self.api_key:
            self.openai_client = AsyncOpenAI(api_key=self.api_key)
        
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all MCP handlers"""
        
        @self.server.list_prompts()
        async def handle_list_prompts() -> list[types.Prompt]:
            """List available prompts"""
            return [
                types.Prompt(
                    name="code_review",
                    description="Comprehensive code review prompt",
                    arguments=[
                        types.PromptArgument(
                            name="language",
                            description="Programming language",
                            required=True
                        ),
                        types.PromptArgument(
                            name="focus_areas",
                            description="Specific areas to focus on",
                            required=False
                        )
                    ]
                ),
                types.Prompt(
                    name="system_design",
                    description="System design and architecture prompt",
                    arguments=[
                        types.PromptArgument(
                            name="requirements",
                            description="System requirements",
                            required=True
                        ),
                        types.PromptArgument(
                            name="scale",
                            description="Expected scale (users, requests/sec)",
                            required=False
                        )
                    ]
                ),
                types.Prompt(
                    name="data_analysis",
                    description="Data analysis and insights prompt",
                    arguments=[
                        types.PromptArgument(
                            name="data_description",
                            description="Description of the data",
                            required=True
                        ),
                        types.PromptArgument(
                            name="analysis_goals",
                            description="What insights are needed",
                            required=True
                        )
                    ]
                )
            ]
        
        @self.server.get_prompt()
        async def handle_get_prompt(
            name: str,
            arguments: Optional[Dict[str, str]] = None
        ) -> types.GetPromptResult:
            """Get a specific prompt"""
            
            if name == "code_review":
                language = arguments.get("language", "python")
                focus_areas = arguments.get("focus_areas", "all aspects")
                
                return types.GetPromptResult(
                    description="Expert code review",
                    messages=[
                        types.PromptMessage(
                            role="system",
                            content=f"""You are an expert {language} code reviewer with deep knowledge of:
- Best practices and design patterns
- Performance optimization
- Security vulnerabilities
- Code maintainability
- Testing strategies

Focus particularly on: {focus_areas}"""
                        ),
                        types.PromptMessage(
                            role="user",
                            content="Please review the following code and provide detailed feedback."
                        )
                    ]
                )
            
            elif name == "system_design":
                requirements = arguments.get("requirements", "")
                scale = arguments.get("scale", "medium scale")
                
                return types.GetPromptResult(
                    description="System design expert",
                    messages=[
                        types.PromptMessage(
                            role="system",
                            content=f"""You are a senior system architect with expertise in:
- Distributed systems
- Microservices architecture
- Database design
- Caching strategies
- Load balancing
- Message queuing

Design for: {scale}"""
                        ),
                        types.PromptMessage(
                            role="user",
                            content=f"Design a system with these requirements: {requirements}"
                        )
                    ]
                )
            
            elif name == "data_analysis":
                data_desc = arguments.get("data_description", "")
                goals = arguments.get("analysis_goals", "")
                
                return types.GetPromptResult(
                    description="Data analysis expert",
                    messages=[
                        types.PromptMessage(
                            role="system",
                            content="""You are a data scientist with expertise in:
- Statistical analysis
- Machine learning
- Data visualization
- Pattern recognition
- Predictive modeling"""
                        ),
                        types.PromptMessage(
                            role="user",
                            content=f"Analyze this data: {data_desc}\nGoals: {goals}"
                        )
                    ]
                )
            
            else:
                raise ValueError(f"Unknown prompt: {name}")
        
        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            """List all available tools"""
            tools = [
                types.Tool(
                    name="create_conversation",
                    description="Create a new conversation session",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "session_id": {
                                "type": "string",
                                "description": "Unique session identifier"
                            },
                            "system_prompt": {
                                "type": "string",
                                "description": "System prompt for the conversation"
                            },
                            "model": {
                                "type": "string",
                                "enum": [m.value for m in ModelType],
                                "description": "Model to use"
                            }
                        },
                        "required": ["session_id"]
                    }
                ),
                types.Tool(
                    name="continue_conversation",
                    description="Continue an existing conversation",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "session_id": {
                                "type": "string",
                                "description": "Session identifier"
                            },
                            "message": {
                                "type": "string",
                                "description": "User message"
                            }
                        },
                        "required": ["session_id", "message"]
                    }
                ),
                types.Tool(
                    name="create_embedding",
                    description="Create text embeddings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to embed"
                            },
                            "model": {
                                "type": "string",
                                "enum": ["text-embedding-3-small", "text-embedding-3-large"],
                                "description": "Embedding model"
                            }
                        },
                        "required": ["text"]
                    }
                ),
                types.Tool(
                    name="compare_embeddings",
                    description="Compare similarity between texts",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text1": {
                                "type": "string",
                                "description": "First text"
                            },
                            "text2": {
                                "type": "string",
                                "description": "Second text"
                            }
                        },
                        "required": ["text1", "text2"]
                    }
                ),
                types.Tool(
                    name="function_calling",
                    description="Use ChatGPT with function calling",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "User message"
                            },
                            "functions": {
                                "type": "array",
                                "description": "Available functions",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                        "description": {"type": "string"},
                                        "parameters": {"type": "object"}
                                    }
                                }
                            }
                        },
                        "required": ["message", "functions"]
                    }
                ),
                types.Tool(
                    name="moderate_content",
                    description="Check content for safety",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "Content to moderate"
                            }
                        },
                        "required": ["content"]
                    }
                ),
                types.Tool(
                    name="generate_image_prompt",
                    description="Generate DALL-E image prompt",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "description": {
                                "type": "string",
                                "description": "What you want to create"
                            },
                            "style": {
                                "type": "string",
                                "enum": ["realistic", "artistic", "cartoon", "technical"],
                                "description": "Image style"
                            }
                        },
                        "required": ["description"]
                    }
                )
            ]
            
            return tools
        
        @self.server.call_tool()
        async def handle_call_tool(
            name: str,
            arguments: Optional[Dict[str, Any]] = None
        ) -> list[types.TextContent]:
            """Handle tool execution"""
            
            if not self.openai_client:
                return [types.TextContent(
                    type="text",
                    text="Error: OpenAI not configured. Set OPENAI_API_KEY."
                )]
            
            try:
                if name == "create_conversation":
                    result = await self._create_conversation(arguments)
                
                elif name == "continue_conversation":
                    result = await self._continue_conversation(arguments)
                
                elif name == "create_embedding":
                    result = await self._create_embedding(arguments)
                
                elif name == "compare_embeddings":
                    result = await self._compare_embeddings(arguments)
                
                elif name == "function_calling":
                    result = await self._function_calling(arguments)
                
                elif name == "moderate_content":
                    result = await self._moderate_content(arguments)
                
                elif name == "generate_image_prompt":
                    result = await self._generate_image_prompt(arguments)
                
                else:
                    result = f"Unknown tool: {name}"
                
                return [types.TextContent(type="text", text=result)]
                
            except Exception as e:
                logger.error(f"Tool error: {e}")
                return [types.TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]
    
    async def _create_conversation(self, args: Dict[str, Any]) -> str:
        """Create a new conversation session"""
        session_id = args.get("session_id")
        system_prompt = args.get("system_prompt", "You are a helpful assistant.")
        model = args.get("model", self.model)
        
        self.conversations[session_id] = ConversationContext(
            messages=[{"role": "system", "content": system_prompt}],
            system_prompt=system_prompt,
            model=model,
            temperature=0.7,
            max_tokens=1000
        )
        
        return json.dumps({
            "status": "created",
            "session_id": session_id,
            "model": model,
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    async def _continue_conversation(self, args: Dict[str, Any]) -> str:
        """Continue an existing conversation"""
        session_id = args.get("session_id")
        message = args.get("message")
        
        if session_id not in self.conversations:
            return json.dumps({
                "error": f"Session {session_id} not found",
                "hint": "Use create_conversation first"
            })
        
        context = self.conversations[session_id]
        context.messages.append({"role": "user", "content": message})
        
        response = await self.openai_client.chat.completions.create(
            model=context.model,
            messages=context.messages,
            temperature=context.temperature,
            max_tokens=context.max_tokens
        )
        
        assistant_message = response.choices[0].message.content
        context.messages.append({"role": "assistant", "content": assistant_message})
        
        return json.dumps({
            "response": assistant_message,
            "session_id": session_id,
            "message_count": len(context.messages),
            "model": context.model,
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    async def _create_embedding(self, args: Dict[str, Any]) -> str:
        """Create text embeddings"""
        text = args.get("text")
        model = args.get("model", "text-embedding-3-small")
        
        response = await self.openai_client.embeddings.create(
            input=text,
            model=model
        )
        
        embedding = response.data[0].embedding
        
        return json.dumps({
            "model": model,
            "dimensions": len(embedding),
            "embedding": embedding[:10] + ["..."] if len(embedding) > 10 else embedding,
            "full_embedding_available": True,
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    async def _compare_embeddings(self, args: Dict[str, Any]) -> str:
        """Compare similarity between texts"""
        text1 = args.get("text1")
        text2 = args.get("text2")
        
        # Create embeddings
        response1 = await self.openai_client.embeddings.create(
            input=text1,
            model="text-embedding-3-small"
        )
        response2 = await self.openai_client.embeddings.create(
            input=text2,
            model="text-embedding-3-small"
        )
        
        embedding1 = response1.data[0].embedding
        embedding2 = response2.data[0].embedding
        
        # Calculate cosine similarity
        if NUMPY_AVAILABLE:
            import numpy as np
            similarity = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
        else:
            # Simple dot product without numpy
            dot_product = sum(a * b for a, b in zip(embedding1, embedding2))
            norm1 = sum(a * a for a in embedding1) ** 0.5
            norm2 = sum(b * b for b in embedding2) ** 0.5
            similarity = dot_product / (norm1 * norm2)
        
        return json.dumps({
            "text1_preview": text1[:100] + "..." if len(text1) > 100 else text1,
            "text2_preview": text2[:100] + "..." if len(text2) > 100 else text2,
            "similarity_score": float(similarity),
            "similarity_percentage": f"{similarity * 100:.2f}%",
            "interpretation": self._interpret_similarity(similarity),
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    def _interpret_similarity(self, score: float) -> str:
        """Interpret similarity score"""
        if score > 0.9:
            return "Very similar - likely discussing the same topic"
        elif score > 0.7:
            return "Similar - related topics"
        elif score > 0.5:
            return "Somewhat similar - some overlap"
        elif score > 0.3:
            return "Slightly similar - distant relationship"
        else:
            return "Not similar - different topics"
    
    async def _function_calling(self, args: Dict[str, Any]) -> str:
        """Use ChatGPT with function calling"""
        message = args.get("message")
        functions = args.get("functions", [])
        
        # Convert functions to OpenAI format
        tools = []
        for func in functions:
            tools.append({
                "type": "function",
                "function": {
                    "name": func.get("name"),
                    "description": func.get("description"),
                    "parameters": func.get("parameters", {})
                }
            })
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": message}
            ],
            tools=tools if tools else None,
            tool_choice="auto" if tools else None
        )
        
        message_content = response.choices[0].message
        
        result = {
            "response": message_content.content,
            "timestamp": datetime.now().isoformat()
        }
        
        # Check if function was called
        if message_content.tool_calls:
            result["function_calls"] = []
            for tool_call in message_content.tool_calls:
                result["function_calls"].append({
                    "function": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments)
                })
        
        return json.dumps(result, indent=2)
    
    async def _moderate_content(self, args: Dict[str, Any]) -> str:
        """Check content for safety using moderation API"""
        content = args.get("content")
        
        response = await self.openai_client.moderations.create(
            input=content
        )
        
        result = response.results[0]
        
        return json.dumps({
            "flagged": result.flagged,
            "categories": {
                "sexual": result.categories.sexual,
                "hate": result.categories.hate,
                "harassment": result.categories.harassment,
                "self_harm": result.categories.self_harm,
                "violence": result.categories.violence,
            },
            "category_scores": {
                "sexual": result.category_scores.sexual,
                "hate": result.category_scores.hate,
                "harassment": result.category_scores.harassment,
                "self_harm": result.category_scores.self_harm,
                "violence": result.category_scores.violence,
            },
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    async def _generate_image_prompt(self, args: Dict[str, Any]) -> str:
        """Generate optimized DALL-E prompt"""
        description = args.get("description")
        style = args.get("style", "realistic")
        
        style_prompts = {
            "realistic": "photorealistic, high detail, professional photography",
            "artistic": "artistic, painterly, creative interpretation",
            "cartoon": "cartoon style, animated, colorful, playful",
            "technical": "technical drawing, blueprint, schematic, precise"
        }
        
        prompt = f"Create an optimized DALL-E image generation prompt for: {description}. Style: {style_prompts.get(style, style)}"
        
        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert at creating DALL-E prompts."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return json.dumps({
            "original_description": description,
            "style": style,
            "optimized_prompt": response.choices[0].message.content,
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    async def run(self):
        """Run the server"""
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="chatgpt-advanced-mcp",
                    server_version="2.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )


async def main():
    """Main entry point"""
    logger.info("Starting Advanced ChatGPT MCP Server...")
    server = AdvancedChatGPTServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())