#!/usr/bin/env python3
"""
Multi-AI MCP Server - Enables Claude, Gemini, and ChatGPT to work together
This server provides tools for AI models to communicate and collaborate
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
import os
from pathlib import Path

# MCP imports
from mcp import ClientSession, StdioServerParameters
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool, TextContent, ImageContent, EmbeddedResource,
    LoggingLevel, CompletionRequest, CompletionResult
)

# AI client imports
import openai
import google.generativeai as genai
from anthropic import Anthropic

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MultiAICoordinator:
    """Coordinates communication between multiple AI models"""
    
    def __init__(self):
        self.claude_client = None
        self.gemini_client = None
        self.openai_client = None
        self.shared_context = {}
        self.task_queue = asyncio.Queue()
        self.results_cache = {}
        
    def initialize_clients(self):
        """Initialize AI clients with API keys from environment"""
        try:
            # Initialize Claude
            if os.getenv("ANTHROPIC_API_KEY"):
                self.claude_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
                logger.info("Claude client initialized")
            
            # Initialize Gemini
            if os.getenv("GOOGLE_API_KEY"):
                genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
                self.gemini_client = genai.GenerativeModel('gemini-pro')
                logger.info("Gemini client initialized")
            
            # Initialize OpenAI
            if os.getenv("OPENAI_API_KEY"):
                self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
                logger.info("OpenAI client initialized")
                
        except Exception as e:
            logger.error(f"Error initializing AI clients: {e}")
    
    async def delegate_task(self, task: Dict[str, Any], preferred_ai: str = "auto") -> Dict[str, Any]:
        """
        Delegate a task to the most appropriate AI model
        
        Args:
            task: Task dictionary with 'type', 'prompt', and optional 'context'
            preferred_ai: 'claude', 'gemini', 'openai', or 'auto'
        
        Returns:
            Result dictionary with 'ai_used', 'response', and 'metadata'
        """
        task_type = task.get("type", "general")
        prompt = task.get("prompt", "")
        context = task.get("context", {})
        
        # Auto-select AI based on task type
        if preferred_ai == "auto":
            if task_type in ["code_generation", "code_review", "debugging"]:
                preferred_ai = "claude"
            elif task_type in ["creative_writing", "translation", "summarization"]:
                preferred_ai = "gemini"
            elif task_type in ["data_analysis", "math", "reasoning"]:
                preferred_ai = "openai"
            else:
                # Default fallback order
                preferred_ai = "claude"
        
        # Try preferred AI first, then fallback to others
        ai_order = [preferred_ai]
        for ai in ["claude", "gemini", "openai"]:
            if ai != preferred_ai:
                ai_order.append(ai)
        
        for ai_name in ai_order:
            try:
                if ai_name == "claude" and self.claude_client:
                    response = await self._query_claude(prompt, context)
                    return {"ai_used": "claude", "response": response, "metadata": {"timestamp": datetime.now().isoformat()}}
                
                elif ai_name == "gemini" and self.gemini_client:
                    response = await self._query_gemini(prompt, context)
                    return {"ai_used": "gemini", "response": response, "metadata": {"timestamp": datetime.now().isoformat()}}
                
                elif ai_name == "openai" and self.openai_client:
                    response = await self._query_openai(prompt, context)
                    return {"ai_used": "openai", "response": response, "metadata": {"timestamp": datetime.now().isoformat()}}
                    
            except Exception as e:
                logger.warning(f"Failed to query {ai_name}: {e}")
                continue
        
        return {"error": "No AI service available", "task": task}
    
    async def _query_claude(self, prompt: str, context: Dict) -> str:
        """Query Claude API"""
        try:
            message = self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
                system=context.get("system_prompt", "You are a helpful AI assistant.")
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Claude query error: {e}")
            raise
    
    async def _query_gemini(self, prompt: str, context: Dict) -> str:
        """Query Gemini API"""
        try:
            response = self.gemini_client.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini query error: {e}")
            raise
    
    async def _query_openai(self, prompt: str, context: Dict) -> str:
        """Query OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": context.get("system_prompt", "You are a helpful AI assistant.")},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4096
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI query error: {e}")
            raise
    
    async def collaborative_task(self, task_description: str, steps: List[Dict]) -> Dict[str, Any]:
        """
        Execute a multi-step task using multiple AIs collaboratively
        
        Args:
            task_description: Overall task description
            steps: List of step dictionaries with 'description', 'ai', and 'depends_on'
        
        Returns:
            Combined results from all AIs
        """
        results = {"task": task_description, "steps": [], "final_output": ""}
        context = {"previous_results": []}
        
        for i, step in enumerate(steps):
            step_result = {
                "step_number": i + 1,
                "description": step["description"],
                "ai": step.get("ai", "auto")
            }
            
            # Build prompt with context from previous steps
            prompt = step["description"]
            if context["previous_results"]:
                prompt = f"Previous steps:\n"
                for prev in context["previous_results"]:
                    prompt += f"- {prev['description']}: {prev['result'][:200]}...\n"
                prompt += f"\nCurrent task: {step['description']}"
            
            # Execute step
            result = await self.delegate_task(
                {
                    "type": step.get("type", "general"),
                    "prompt": prompt,
                    "context": context
                },
                preferred_ai=step.get("ai", "auto")
            )
            
            step_result["result"] = result["response"]
            step_result["ai_used"] = result.get("ai_used", "unknown")
            
            results["steps"].append(step_result)
            context["previous_results"].append({
                "description": step["description"],
                "result": result["response"]
            })
        
        # Generate final summary using Claude
        if self.claude_client:
            summary_prompt = f"Task: {task_description}\n\nSteps completed:\n"
            for step in results["steps"]:
                summary_prompt += f"{step['step_number']}. {step['description']} (by {step['ai_used']})\n"
            summary_prompt += "\nPlease provide a concise summary of the completed task and its outcomes."
            
            summary = await self._query_claude(summary_prompt, {})
            results["final_output"] = summary
        
        return results

class MultiAIMCPServer:
    """MCP Server that provides tools for multi-AI collaboration"""
    
    def __init__(self):
        self.server = Server("multi-ai-mcp")
        self.coordinator = MultiAICoordinator()
        self.setup_handlers()
        
    def setup_handlers(self):
        """Set up MCP tool handlers"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available tools for AI collaboration"""
            return [
                Tool(
                    name="query_ai",
                    description="Query a specific AI model (Claude, Gemini, or OpenAI)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "ai": {
                                "type": "string",
                                "enum": ["claude", "gemini", "openai", "auto"],
                                "description": "Which AI to query (auto selects best for task)"
                            },
                            "prompt": {
                                "type": "string",
                                "description": "The prompt to send to the AI"
                            },
                            "task_type": {
                                "type": "string",
                                "enum": ["code_generation", "code_review", "debugging", "creative_writing", 
                                        "translation", "summarization", "data_analysis", "math", "reasoning", "general"],
                                "description": "Type of task for auto-selection"
                            }
                        },
                        "required": ["prompt"]
                    }
                ),
                Tool(
                    name="collaborative_analysis",
                    description="Perform multi-step analysis using multiple AIs",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "task": {
                                "type": "string",
                                "description": "Overall task description"
                            },
                            "steps": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "description": {"type": "string"},
                                        "ai": {"type": "string", "enum": ["claude", "gemini", "openai", "auto"]},
                                        "type": {"type": "string"}
                                    },
                                    "required": ["description"]
                                },
                                "description": "Steps to execute with specific AIs"
                            }
                        },
                        "required": ["task", "steps"]
                    }
                ),
                Tool(
                    name="compare_ai_responses",
                    description="Get responses from multiple AIs for comparison",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "prompt": {
                                "type": "string",
                                "description": "The prompt to send to all AIs"
                            },
                            "ais": {
                                "type": "array",
                                "items": {"type": "string", "enum": ["claude", "gemini", "openai"]},
                                "description": "Which AIs to query"
                            }
                        },
                        "required": ["prompt"]
                    }
                ),
                Tool(
                    name="share_context",
                    description="Share context between AI models",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "key": {
                                "type": "string",
                                "description": "Context key"
                            },
                            "value": {
                                "type": "string",
                                "description": "Context value to share"
                            },
                            "operation": {
                                "type": "string",
                                "enum": ["set", "get", "append"],
                                "description": "Operation to perform"
                            }
                        },
                        "required": ["key", "operation"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Execute a tool call"""
            
            if name == "query_ai":
                result = await self.coordinator.delegate_task(
                    {
                        "type": arguments.get("task_type", "general"),
                        "prompt": arguments["prompt"],
                        "context": {}
                    },
                    preferred_ai=arguments.get("ai", "auto")
                )
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
            elif name == "collaborative_analysis":
                result = await self.coordinator.collaborative_task(
                    arguments["task"],
                    arguments["steps"]
                )
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
            elif name == "compare_ai_responses":
                ais = arguments.get("ais", ["claude", "gemini", "openai"])
                prompt = arguments["prompt"]
                responses = {}
                
                for ai in ais:
                    try:
                        result = await self.coordinator.delegate_task(
                            {"type": "general", "prompt": prompt, "context": {}},
                            preferred_ai=ai
                        )
                        responses[ai] = result["response"]
                    except Exception as e:
                        responses[ai] = f"Error: {str(e)}"
                
                return [TextContent(type="text", text=json.dumps(responses, indent=2))]
            
            elif name == "share_context":
                key = arguments["key"]
                operation = arguments["operation"]
                
                if operation == "set":
                    self.coordinator.shared_context[key] = arguments.get("value", "")
                    return [TextContent(type="text", text=f"Context '{key}' set")]
                
                elif operation == "get":
                    value = self.coordinator.shared_context.get(key, "Not found")
                    return [TextContent(type="text", text=value)]
                
                elif operation == "append":
                    if key in self.coordinator.shared_context:
                        self.coordinator.shared_context[key] += "\n" + arguments.get("value", "")
                    else:
                        self.coordinator.shared_context[key] = arguments.get("value", "")
                    return [TextContent(type="text", text=f"Context '{key}' updated")]
            
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    
    async def run(self):
        """Run the MCP server"""
        self.coordinator.initialize_clients()
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                StdioServerParameters(
                    transport="stdio",
                    capabilities={
                        "tools": {},
                        "completion": {},
                        "resources": {}
                    }
                )
            )

async def main():
    """Main entry point"""
    server = MultiAIMCPServer()
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())