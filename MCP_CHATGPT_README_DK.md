# MCP Server for ChatGPT Integration

A Model Context Protocol (MCP) server that provides seamless integration with ChatGPT and OpenAI's API, enabling advanced AI capabilities through a standardized protocol.

## Features

### Basic Server (`mcp_chatgpt_server.py`)
- **Chat Completion**: Send messages to ChatGPT and receive responses
- **Code Analysis**: Review, optimize, explain, debug, and security analysis
- **Code Generation**: Generate code based on requirements
- **Translation**: Translate text between languages
- **Summarization**: Create summaries in various styles

### Advanced Server (`mcp_chatgpt_advanced.py`)
- All features from basic server plus:
- **Conversation Management**: Create and maintain conversation sessions
- **Embeddings**: Create and compare text embeddings
- **Function Calling**: Use ChatGPT with function calling capabilities
- **Content Moderation**: Check content for safety
- **Image Prompt Generation**: Generate optimized DALL-E prompts
- **Custom Prompts**: Pre-configured expert prompts for various tasks

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements_mcp.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

3. **Verify installation:**
```bash
python -c "import mcp; import openai; print('Dependencies installed successfully')"
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Default model to use (default: gpt-4)
- `OPENAI_ORG_ID`: Organization ID (optional)
- `LOG_LEVEL`: Logging level (default: INFO)

### MCP Configuration
The `mcp_config.json` file contains server configurations:
```json
{
  "mcpServers": {
    "chatgpt": {
      "command": "python",
      "args": ["mcp_chatgpt_server.py"],
      "env": {
        "OPENAI_API_KEY": "${OPENAI_API_KEY}",
        "OPENAI_MODEL": "gpt-4"
      }
    }
  }
}
```

## Usage

### Starting the Basic Server
```bash
python mcp_chatgpt_server.py
```

### Starting the Advanced Server
```bash
python mcp_chatgpt_advanced.py
```

### Using with Claude Desktop
Add to your Claude Desktop configuration:
```json
{
  "mcpServers": {
    "chatgpt": {
      "command": "python",
      "args": ["G:/path/to/mcp_chatgpt_server.py"]
    }
  }
}
```

## Available Tools

### Basic Tools

#### chat_completion
Send a message to ChatGPT:
```json
{
  "message": "Explain quantum computing",
  "system_prompt": "You are a physics teacher",
  "temperature": 0.7,
  "max_tokens": 1000
}
```

#### analyze_code
Analyze code for various purposes:
```json
{
  "code": "def factorial(n): return 1 if n <= 1 else n * factorial(n-1)",
  "language": "python",
  "analysis_type": "optimize"
}
```

#### generate_code
Generate code from requirements:
```json
{
  "requirements": "Create a function to validate email addresses",
  "language": "python",
  "style": "production"
}
```

### Advanced Tools

#### create_conversation
Start a new conversation session:
```json
{
  "session_id": "user-123",
  "system_prompt": "You are a helpful coding assistant",
  "model": "gpt-4"
}
```

#### continue_conversation
Continue an existing conversation:
```json
{
  "session_id": "user-123",
  "message": "How can I optimize this function?"
}
```

#### create_embedding
Generate text embeddings:
```json
{
  "text": "Machine learning is transforming industries",
  "model": "text-embedding-3-small"
}
```

#### compare_embeddings
Compare similarity between texts:
```json
{
  "text1": "AI is revolutionizing technology",
  "text2": "Artificial intelligence transforms tech industry"
}
```

#### function_calling
Use ChatGPT with function calling:
```json
{
  "message": "What's the weather in Tokyo?",
  "functions": [
    {
      "name": "get_weather",
      "description": "Get weather for a location",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {"type": "string"}
        }
      }
    }
  ]
}
```

## Available Resources

- `chatgpt://models` - List of available models
- `chatgpt://config` - Current configuration
- `chatgpt://capabilities` - Server capabilities

## Available Prompts (Advanced Server)

### code_review
Expert code review with focus on:
- Best practices
- Performance
- Security
- Maintainability

### system_design
System architecture design considering:
- Distributed systems
- Scalability
- Database design
- Caching strategies

### data_analysis
Data analysis expertise for:
- Statistical analysis
- Pattern recognition
- Predictive modeling

## Examples

### Python Integration
```python
import asyncio
from mcp import Client

async def main():
    async with Client("chatgpt") as client:
        # Simple chat
        result = await client.call_tool(
            "chat_completion",
            {"message": "Hello, ChatGPT!"}
        )
        print(result)
        
        # Code analysis
        code_review = await client.call_tool(
            "analyze_code",
            {
                "code": "def add(a, b): return a + b",
                "language": "python",
                "analysis_type": "review"
            }
        )
        print(code_review)

asyncio.run(main())
```

### JavaScript Integration
```javascript
const { Client } = require('@modelcontextprotocol/sdk');

async function main() {
  const client = new Client({
    name: 'chatgpt',
    version: '1.0.0',
  });

  await client.connect();

  // Chat with GPT
  const response = await client.callTool('chat_completion', {
    message: 'Explain async/await in JavaScript',
    temperature: 0.7
  });

  console.log(response);
}

main();
```

## API Models

### Supported OpenAI Models
- `gpt-4` - Most capable model
- `gpt-4-turbo` - Faster, cost-effective
- `gpt-3.5-turbo` - Fast and economical
- `gpt-4o` - Optimized version
- `gpt-4o-mini` - Smaller, faster variant

### Embedding Models
- `text-embedding-3-small` - Efficient embeddings
- `text-embedding-3-large` - High-quality embeddings

## Error Handling

The server includes comprehensive error handling:
- API key validation
- Rate limit handling
- Network error recovery
- Invalid request validation

## Security

- API keys are never logged
- Content moderation available
- Secure environment variable handling
- Input validation on all endpoints

## Performance

- Async/await for non-blocking operations
- Connection pooling for API requests
- Efficient embedding comparisons
- Streaming support for long responses

## Troubleshooting

### Common Issues

1. **"OpenAI client not initialized"**
   - Ensure `OPENAI_API_KEY` is set in environment

2. **"Module 'mcp' not found"**
   - Install dependencies: `pip install -r requirements_mcp.txt`

3. **Rate limiting errors**
   - Implement exponential backoff
   - Consider using different model tiers

4. **Connection timeouts**
   - Check network connectivity
   - Verify API endpoint accessibility

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Create an issue in the repository
- Check existing documentation
- Review error logs for debugging

## Changelog

### Version 2.0.0
- Added advanced server with extended features
- Conversation management
- Embedding support
- Function calling capabilities

### Version 1.0.0
- Initial release
- Basic ChatGPT integration
- Core MCP implementation