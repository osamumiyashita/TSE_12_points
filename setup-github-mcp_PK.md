# GitHub MCP Setup Guide

## Overview

This guide will help you set up GitHub integration for the LSS Ranking System using the Model Context Protocol (MCP).

## Prerequisites

1. Node.js (v18 or higher)
2. Python 3.11+
3. Docker and Docker Compose
4. GitHub account with repository access

## Step 1: Create GitHub Personal Access Token

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Select the following scopes:
   - `repo` (Full control of private repositories)
   - `read:user` (Read user profile data)
   - `user:email` (Access user email addresses)
   - `write:repo_hook` (Write repository hooks)

4. Copy the generated token

## Step 2: Configure Environment Variables

Edit the `.env` file and update the following variables:

```bash
# GitHub MCP設定
GITHUB_TOKEN=your-actual-github-token-here
GITHUB_OWNER=your-github-username-or-organization
GITHUB_REPO=your-repository-name
```

## Step 3: Install Dependencies

Run the following commands:

```bash
# Install Node.js dependencies
npm install

# Install Python dependencies (if not already done)
pip install -r requirements.txt
```

## Step 4: Test GitHub Connection

### Using the API endpoint:

1. Start the application:
   ```bash
   make up
   ```

2. Test the GitHub connection:
   ```bash
   curl http://localhost:8000/api/v1/github/test
   ```

### Using the test script:
```bash
npm run test-mcp
```

## Available GitHub API Endpoints

Once configured, the following endpoints will be available:

- `GET /api/v1/github/test` - Test GitHub connection
- `GET /api/v1/github/repo` - Get repository information
- `GET /api/v1/github/issues` - List issues
- `POST /api/v1/github/issues` - Create issue
- `GET /api/v1/github/pulls` - List pull requests  
- `GET /api/v1/github/commits` - List commits

## API Documentation

Visit `http://localhost:8000/docs` to see the interactive API documentation with all GitHub endpoints.

## Usage Examples

### Get Repository Information
```bash
curl "http://localhost:8000/api/v1/github/repo?owner=octocat&repo=Hello-World"
```

### List Issues
```bash
curl "http://localhost:8000/api/v1/github/issues?state=open&limit=5"
```

### Create Issue
```bash
curl -X POST "http://localhost:8000/api/v1/github/issues" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "New Issue",
    "body": "Issue description",
    "labels": ["bug", "priority:high"]
  }'
```

## Troubleshooting

### Common Issues:

1. **401 Unauthorized**: Check that your GitHub token is valid and has the required scopes
2. **404 Not Found**: Verify that the repository owner and name are correct
3. **Rate Limiting**: GitHub API has rate limits. Check your token's rate limit status

### Debug Commands:

```bash
# Check if GitHub token is working
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/user

# Test repository access
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/repos/OWNER/REPO
```

## Security Notes

- Never commit your GitHub token to version control
- Use environment variables or secure secret management
- Regularly rotate your access tokens
- Limit token scopes to only what's needed

## Advanced Configuration

### Custom MCP Server

If you want to use a different MCP server, update `.mcp/config.json`:

```json
{
  "mcpServers": {
    "github": {
      "command": "your-custom-mcp-server",
      "args": ["--config", "path/to/config"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

## Support

For issues or questions:
1. Check the application logs: `make logs`
2. Verify your GitHub token permissions
3. Test the GitHub API directly using curl
4. Check the FastAPI documentation at `/docs`