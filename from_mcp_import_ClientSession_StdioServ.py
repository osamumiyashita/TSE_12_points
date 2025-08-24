from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Create a simple MCP server
async def run_server():
    server_params = StdioServerParameters(
        command="python",
        args=["your_mcp_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize and use the session
            await session.initialize()