#!/usr/bin/env python3
"""
Setup verification script for LSS Ranking System with GitHub MCP
"""
import os
import json
from pathlib import Path


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists"""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False


def check_env_var(var_name: str, description: str) -> bool:
    """Check if environment variable is set"""
    value = os.getenv(var_name)
    if value and value != f"your-{var_name.lower().replace('_', '-')}-here":
        print(f"✅ {description}: {var_name} is set")
        return True
    else:
        print(f"❌ {description}: {var_name} is not configured")
        return False


def main():
    """Main verification function"""
    print("=" * 60)
    print("LSS Ranking System + GitHub MCP Setup Verification")
    print("=" * 60)
    
    success_count = 0
    total_checks = 0
    
    # Load .env file
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
    
    print("\n📁 Core Files Check:")
    checks = [
        (".env", "Environment variables file"),
        ("requirements.txt", "Python dependencies"),
        ("package.json", "Node.js dependencies"),
        ("docker-compose.yml", "Docker Compose configuration"),
        ("Dockerfile", "Docker configuration"),
        ("Makefile", "Build automation"),
        ("app/main.py", "FastAPI application"),
        ("app/mcp_client.py", "GitHub MCP client"),
        (".mcp/config.json", "MCP configuration"),
        ("tests/test_main.py", "Test suite"),
    ]
    
    for filepath, description in checks:
        if check_file_exists(filepath, description):
            success_count += 1
        total_checks += 1
    
    print("\n🔧 Environment Variables Check:")
    env_checks = [
        ("GITHUB_TOKEN", "GitHub Personal Access Token"),
        ("SECRET_KEY", "Application secret key"),
        ("DATABASE_URL", "Database connection string"),
    ]
    
    for var_name, description in env_checks:
        if check_env_var(var_name, description):
            success_count += 1
        total_checks += 1
    
    print("\n📦 Directory Structure Check:")
    directories = [
        ("app", "Application code"),
        ("tests", "Test files"),
        ("scripts", "Utility scripts"),
        (".mcp", "MCP configuration"),
    ]
    
    for dirname, description in directories:
        if check_file_exists(dirname, f"{description} directory"):
            success_count += 1
        total_checks += 1
    
    print("\n" + "=" * 60)
    print(f"Setup Status: {success_count}/{total_checks} checks passed")
    
    if success_count == total_checks:
        print("🎉 Setup is complete! All checks passed.")
        print("\nNext steps:")
        print("1. Configure your GitHub token in .env file")
        print("2. Run: make up")
        print("3. Visit: http://localhost:8000/docs")
        print("4. Test GitHub integration: make test-github")
    else:
        print("⚠️  Setup needs attention. Please fix the failed checks above.")
        
        if not check_env_var("GITHUB_TOKEN", ""):
            print("\n📋 To set up GitHub integration:")
            print("1. Create a GitHub Personal Access Token")
            print("2. Update GITHUB_TOKEN in .env file")
            print("3. Set GITHUB_OWNER and GITHUB_REPO in .env file")
    
    print("=" * 60)


if __name__ == "__main__":
    main()