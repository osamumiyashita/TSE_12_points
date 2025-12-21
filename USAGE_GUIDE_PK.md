# GitHub MCP Usage Guide

## 🚀 Getting Started

### Step 1: Configure GitHub Token
1. Get a GitHub Personal Access Token from: https://github.com/settings/tokens
2. Update `.env` file with your token:
   ```bash
   GITHUB_TOKEN=your_actual_token_here
   GITHUB_OWNER=your_github_username
   GITHUB_REPO=your_repository_name
   ```

### Step 2: Start the Application
```bash
# Using Docker (recommended)
make up

# Or manually
docker-compose up -d
```

### Step 3: Verify Setup
```bash
# Check if everything is configured correctly
python verify-setup.py

# Test GitHub connection
make test-github
```

## 🌐 API Endpoints

Once running, visit http://localhost:8000/docs to see all endpoints.

### Core GitHub Endpoints:

#### 1. Test Connection
```bash
curl http://localhost:8000/api/v1/github/test
```
**Response:**
```json
{
  "status": "success",
  "user": "your-username",
  "name": "Your Name",
  "timestamp": "2025-07-31T04:45:00"
}
```

#### 2. Get Repository Information
```bash
curl "http://localhost:8000/api/v1/github/repo?owner=octocat&repo=Hello-World"
```
**Response:**
```json
{
  "id": 1296269,
  "name": "Hello-World",
  "full_name": "octocat/Hello-World",
  "description": "This your first repo!",
  "stargazers_count": 80,
  "language": "C"
}
```

#### 3. List Issues
```bash
# List open issues
curl "http://localhost:8000/api/v1/github/issues?state=open&limit=5"

# List closed issues
curl "http://localhost:8000/api/v1/github/issues?state=closed&limit=5"
```

#### 4. Create New Issue
```bash
curl -X POST "http://localhost:8000/api/v1/github/issues" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Bug: Application crashes on startup",
    "body": "Detailed description of the bug...",
    "labels": ["bug", "priority:high"]
  }'
```

#### 5. List Pull Requests
```bash
curl "http://localhost:8000/api/v1/github/pulls?state=open&limit=10"
```

#### 6. List Recent Commits
```bash
curl "http://localhost:8000/api/v1/github/commits?limit=10"
```

## 🛠 Development Usage

### Using Python Directly

```python
import asyncio
from app.mcp_client import get_github_client

async def example():
    client = get_github_client()
    
    # Test connection
    result = await client.test_connection()
    print(f"Connected as: {result['user']}")
    
    # Get repository info
    repo = await client.get_repository_info("octocat", "Hello-World")
    print(f"Repo: {repo['full_name']}")
    
    # List issues
    issues = await client.list_issues(limit=5)
    for issue in issues:
        print(f"#{issue['number']}: {issue['title']}")

# Run the example
asyncio.run(example())
```

### Integration with Your Application

```python
from fastapi import FastAPI
from app.mcp_client import get_github_client

app = FastAPI()

@app.get("/my-github-data")
async def get_my_github_data():
    client = get_github_client()
    
    # Get your repository stats
    repo_info = await client.get_repository_info()
    recent_issues = await client.list_issues(limit=5)
    recent_commits = await client.list_commits(limit=5)
    
    return {
        "repository": repo_info,
        "recent_issues": recent_issues,
        "recent_commits": recent_commits
    }
```

## 🎯 Common Use Cases

### 1. **Project Management Dashboard**
```bash
# Get project overview
curl "http://localhost:8000/api/v1/github/repo" | jq '{name, description, stars: .stargazers_count}'

# Get open issues count
curl "http://localhost:8000/api/v1/github/issues?state=open" | jq 'length'

# Get recent activity
curl "http://localhost:8000/api/v1/github/commits?limit=5" | jq '.[].commit.message'
```

### 2. **Issue Tracking Integration**
```bash
# Create issue from external system
curl -X POST "http://localhost:8000/api/v1/github/issues" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Automated Issue: System Alert",
    "body": "Alert triggered at $(date)",
    "labels": ["automated", "alert"]
  }'
```

### 3. **Code Review Automation**
```bash
# Get pending pull requests
curl "http://localhost:8000/api/v1/github/pulls?state=open" | jq '.[].title'

# Monitor commit activity
curl "http://localhost:8000/api/v1/github/commits" | jq '.[].commit.author.name' | sort | uniq -c
```

## 📊 Interactive Web Interface

Visit **http://localhost:8000/docs** for:
- 📖 Complete API documentation
- 🧪 Interactive endpoint testing
- 📝 Request/response examples
- 🔧 Authentication setup

## 🐛 Troubleshooting

### Common Issues:

1. **401 Unauthorized**
   ```bash
   # Check token validity
   curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/user
   ```

2. **404 Not Found**
   ```bash
   # Verify repository exists and you have access
   curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/repos/OWNER/REPO
   ```

3. **Rate Limiting**
   ```bash
   # Check rate limit status
   curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/rate_limit
   ```

### Debug Commands:
```bash
# View application logs
make logs

# Test GitHub connection
make test-github

# Run setup verification
python verify-setup.py

# Check Docker status
docker-compose ps
```

## ⚡ Advanced Features

### Custom Repository Operations
```python
# Get file content
file_content = await client.get_file_content("README.md")

# Search within repository
search_results = await client.search_code("function main")

# Get repository statistics
stats = await client.get_repository_stats()
```

### Webhook Integration
```python
@app.post("/github-webhook")
async def handle_github_webhook(payload: dict):
    # Process GitHub webhook events
    if payload.get("action") == "opened":
        # Handle new issue/PR
        pass
```

### Batch Operations
```python
# Process multiple repositories
repos = ["repo1", "repo2", "repo3"]
for repo in repos:
    issues = await client.list_issues(repo=repo)
    # Process issues...
```

## 🔒 Security Best Practices

1. **Token Management**
   - Use environment variables
   - Rotate tokens regularly
   - Limit token permissions

2. **Rate Limiting**
   - Implement request throttling
   - Cache responses when possible
   - Monitor API usage

3. **Error Handling**
   - Handle network failures gracefully
   - Log errors appropriately
   - Implement retry logic

## 📈 Monitoring & Analytics

```bash
# Monitor API usage
curl "http://localhost:8000/api/v1/github/test" | jq '.timestamp'

# Track response times
time curl "http://localhost:8000/api/v1/github/issues"

# Monitor error rates
grep "GitHub" logs/app.log | grep "ERROR"
```

## 🤝 Support

For help:
1. Check the logs: `make logs`
2. Run diagnostics: `python verify-setup.py`
3. Test connection: `make test-github`
4. Visit documentation: http://localhost:8000/docs