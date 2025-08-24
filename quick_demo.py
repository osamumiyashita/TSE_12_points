#!/usr/bin/env python3
"""
Quick GitHub MCP Demo - Ready to Use!
"""
import os
import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

# Load environment variables
with open('.env', 'r', encoding='utf-8') as f:
    for line in f:
        if '=' in line and not line.startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value

from mcp_client import GitHubMCPClient

async def demo():
    print("=== GitHub MCP Quick Demo ===")
    
    client = GitHubMCPClient()
    
    # 1. Test connection
    print("\n1. Testing connection...")
    result = await client.test_connection()
    print(f"   Status: {result['status']}")
    print(f"   User: {result.get('user', 'Unknown')}")
    
    # 2. Your repositories
    print("\n2. Your available repositories:")
    repos_to_try = ['Test', 'deep-learning-from-scratch', 'value_axis_estimation_flow']
    
    for repo_name in repos_to_try:
        try:
            repo = await client.get_repository_info('osamumiyashita', repo_name)
            print(f"   - {repo['full_name']}: {repo.get('description', 'No description')}")
            
            # Get recent commits
            commits = await client.list_commits('osamumiyashita', repo_name, limit=2)
            print(f"     Latest commit: {commits[0]['commit']['message'].split()[0] if commits else 'None'}")
            
        except Exception as e:
            print(f"   - {repo_name}: Error - {str(e)}")
    
    # 3. Public repository example
    print("\n3. Public repository example (microsoft/vscode):")
    try:
        repo = await client.get_repository_info('microsoft', 'vscode')
        print(f"   Name: {repo['full_name']}")
        print(f"   Stars: {repo.get('stargazers_count', 0):,}")
        print(f"   Language: {repo.get('language', 'Unknown')}")
        
        issues = await client.list_issues('microsoft', 'vscode', limit=3)
        print(f"   Recent issues: {len(issues)} found")
        for issue in issues[:2]:
            print(f"     - #{issue['number']}: {issue['title'][:50]}...")
            
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n=== Demo Complete! ===")
    print("Your GitHub MCP is working and ready to use!")

if __name__ == "__main__":
    asyncio.run(demo())