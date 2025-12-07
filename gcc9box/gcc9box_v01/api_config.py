"""
API Configuration Module for GCC9BOX v01
Handles loading and managing API keys for Gemini and Claude
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIConfig:
    """Manages API configuration and credentials"""
    
    def __init__(self):
        """Initialize API configuration by loading environment variables"""
        self._load_env()
        self.gemini_api_key = os.getenv('GOOGLE_API_KEY')
        self.claude_api_key = os.getenv('ANTHROPIC_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
    def _load_env(self):
        """Load environment variables from .env file"""
        # Try to find .env file in parent directories
        current_dir = Path(__file__).parent
        env_paths = [
            current_dir / '.env',  # Current directory
            current_dir.parent.parent / '.env',  # ranking directory
        ]
        
        for env_path in env_paths:
            if env_path.exists():
                load_dotenv(dotenv_path=env_path)
                logger.info(f"Loaded environment variables from {env_path}")
                return
        
        logger.warning("No .env file found. API keys must be set as environment variables.")
    
    def is_gemini_configured(self) -> bool:
        """Check if Gemini API key is configured"""
        return self.gemini_api_key is not None and len(self.gemini_api_key) > 0
    
    def is_claude_configured(self) -> bool:
        """Check if Claude API key is configured"""
        return self.claude_api_key is not None and len(self.claude_api_key) > 0
    
    def is_openai_configured(self) -> bool:
        """Check if OpenAI API key is configured"""
        return self.openai_api_key is not None and len(self.openai_api_key) > 0
    
    def get_configured_apis(self) -> list[str]:
        """Get list of configured API services"""
        configured = []
        if self.is_gemini_configured():
            configured.append("Gemini")
        if self.is_claude_configured():
            configured.append("Claude")
        if self.is_openai_configured():
            configured.append("OpenAI")
        return configured


class GeminiClient:
    """Wrapper for Google Gemini API"""
    
    def __init__(self, api_key: str):
        """Initialize Gemini client"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.genai = genai
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("Gemini client initialized successfully")
        except ImportError:
            logger.error("google-generativeai package not installed. Run: pip install google-generativeai")
            raise
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate content using Gemini"""
        try:
            response = self.model.generate_content(prompt, **kwargs)
            return response.text
        except Exception as e:
            logger.error(f"Error generating content with Gemini: {e}")
            raise
    
    def generate_stream(self, prompt: str, **kwargs):
        """Generate content using Gemini with streaming"""
        try:
            response = self.model.generate_content(prompt, stream=True, **kwargs)
            return response
        except Exception as e:
            logger.error(f"Error generating streaming content with Gemini: {e}")
            raise


class ClaudeClient:
    """Wrapper for Anthropic Claude API"""
    
    def __init__(self, api_key: str):
        """Initialize Claude client"""
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
            logger.info("Claude client initialized successfully")
        except ImportError:
            logger.error("anthropic package not installed. Run: pip install anthropic")
            raise
    
    def generate(self, prompt: str, model: str = "claude-3-5-sonnet-20241022", 
                 max_tokens: int = 1024, **kwargs) -> str:
        """Generate content using Claude"""
        try:
            message = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                **kwargs
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Error generating content with Claude: {e}")
            raise
    
    def generate_stream(self, prompt: str, model: str = "claude-3-5-sonnet-20241022",
                       max_tokens: int = 1024, **kwargs):
        """Generate content using Claude with streaming"""
        try:
            with self.client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                **kwargs
            ) as stream:
                return stream
        except Exception as e:
            logger.error(f"Error generating streaming content with Claude: {e}")
            raise


# Global API configuration instance
api_config = APIConfig()


def get_gemini_client() -> Optional[GeminiClient]:
    """Get configured Gemini client"""
    if not api_config.is_gemini_configured():
        logger.warning("Gemini API key not configured")
        return None
    return GeminiClient(api_config.gemini_api_key)


def get_claude_client() -> Optional[ClaudeClient]:
    """Get configured Claude client"""
    if not api_config.is_claude_configured():
        logger.warning("Claude API key not configured")
        return None
    return ClaudeClient(api_config.claude_api_key)


if __name__ == "__main__":
    # Test configuration
    print("API Configuration Status:")
    print(f"Configured APIs: {', '.join(api_config.get_configured_apis())}")
    print(f"Gemini: {'✓' if api_config.is_gemini_configured() else '✗'}")
    print(f"Claude: {'✓' if api_config.is_claude_configured() else '✗'}")
    print(f"OpenAI: {'✓' if api_config.is_openai_configured() else '✗'}")
