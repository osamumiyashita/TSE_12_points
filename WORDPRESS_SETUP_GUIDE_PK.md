# WordPress REST API Setup Guide

## 🚀 Quick Setup

Your LSS Ranking System is now equipped with WordPress REST API support! Here's how to set it up and use it.

## 📋 Prerequisites

1. **WordPress Site**: You need a WordPress site (self-hosted or WordPress.com)
2. **API Access**: WordPress REST API is enabled by default in WordPress 4.7+
3. **Authentication**: Username and password or application password

## 🔧 Configuration

### 1. Copy Environment File
```bash
cp .env.example .env
```

### 2. Configure Your WordPress Credentials in `.env`

```bash
# WordPress Configuration
WORDPRESS_SITE_URL=https://your-wordpress-site.com
WORDPRESS_USERNAME=your_username  
WORDPRESS_PASSWORD=your_app_password_or_password
WORDPRESS_API_VERSION=wp/v2
```

### 3. How to Get WordPress REST API Credentials

#### Method 1: Application Passwords (Recommended)
1. **Log into your WordPress admin**
2. **Go to**: Users → Your Profile
3. **Scroll down** to "Application Passwords" section
4. **Enter name**: "LSS Ranking System" 
5. **Click "Add New Application Password"**
6. **Copy the generated password** - use this as `WORDPRESS_PASSWORD`

#### Method 2: Regular WordPress Login
- Use your regular WordPress username and password
- **Warning**: Less secure than application passwords

#### Method 3: Plugin-based Authentication
For advanced setups, you can use plugins like:
- **JWT Authentication for WP REST API**
- **OAuth 1.0a Server**

## 🛠 Installation & Usage

### 1. Install Dependencies
```bash
# Rebuild Docker image with new dependencies
make build

# Start the containers
make up
```

### 2. Test Your WordPress Connection

```python
from app.wordpress_client import WordPressClient

# Initialize client from environment variables
wp = WordPressClient.from_env()

# Test connection
if wp.test_connection():
    print("✅ Connected to WordPress!")
    
    # Get site info
    site_info = wp.get_site_info()
    print(f"Site: {site_info.get('name', 'Unknown')}")
else:
    print("❌ Failed to connect to WordPress")
```

### 3. Basic Operations

#### Get Posts
```python
# Get recent posts
posts = wp.get_posts({'per_page': 10})
for post in posts:
    print(f"Title: {post['title']['rendered']}")
```

#### Create Post
```python
new_post = {
    'title': 'My New Post',
    'content': 'This is the post content.',
    'status': 'draft'  # or 'publish'
}

result = wp.create_post(new_post)
print(f"Created post ID: {result['id']}")
```

#### Upload Media
```python
# Upload an image
media = wp.upload_media(
    file_path='path/to/image.jpg',
    title='My Image',
    alt_text='Alt text for accessibility'
)
print(f"Media URL: {media['source_url']}")
```

## 📍 Where to Put Your WordPress Credentials

Your WordPress credentials should go in the `.env` file at the project root:

```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\.env
```

**Example .env configuration:**
```bash
WORDPRESS_SITE_URL=https://myblog.com
WORDPRESS_USERNAME=admin
WORDPRESS_PASSWORD=abcd efgh ijkl mnop  # Application password
WORDPRESS_API_VERSION=wp/v2
```

## 🔒 Security Best Practices

1. **Use Application Passwords**: More secure than regular passwords
2. **Never commit .env**: The .env file is in .gitignore for security
3. **Use HTTPS**: Always use HTTPS URLs for your WordPress site
4. **Limit Permissions**: Create a dedicated user with minimal required permissions

## 🧪 Testing Your Setup

Create a test script `test_wordpress.py`:

```python
#!/usr/bin/env python3
from app.wordpress_client import WordPressClient

def main():
    wp = WordPressClient.from_env()
    
    print("Testing WordPress connection...")
    if wp.test_connection():
        print("✅ Connection successful!")
        
        # Get site info
        info = wp.get_site_info()
        print(f"Site: {info.get('name', 'Unknown')}")
        
        # Get recent posts
        posts = wp.get_posts({'per_page': 3})
        print(f"Found {len(posts)} recent posts")
        
        for post in posts:
            title = post['title']['rendered']
            print(f"  - {title}")
            
    else:
        print("❌ Connection failed!")
        print("Check your .env configuration")

if __name__ == "__main__":
    main()
```

Run it with:
```bash
make shell  # Enter Docker container
python test_wordpress.py
```

## 🛡 Troubleshooting

### Common Issues:

1. **Authentication Error**: Check username/password
2. **SSL Certificate**: Some sites have SSL issues - may need to disable SSL verification
3. **Plugin Conflicts**: Some security plugins block REST API
4. **WordPress.com vs Self-hosted**: WordPress.com has different authentication

### Debug Steps:
1. Verify your WordPress site URL is correct
2. Test credentials by logging into WordPress admin
3. Check if REST API is accessible: `https://yoursite.com/wp-json/wp/v2/posts`
4. Review WordPress error logs

## 📚 Available Methods

The `WordPressClient` provides these main methods:

**Posts:**
- `get_posts()` - Get all posts
- `get_post(id)` - Get single post
- `create_post(data)` - Create new post
- `update_post(id, data)` - Update existing post
- `delete_post(id)` - Delete post

**Pages:**
- `get_pages()` - Get all pages

**Media:**
- `upload_media(file_path)` - Upload files

**Utilities:**
- `test_connection()` - Test if connection works
- `get_site_info()` - Get WordPress site information

## 🎯 Next Steps

1. Configure your `.env` file with your WordPress credentials
2. Rebuild the Docker environment: `make build && make up`
3. Test the connection using the provided examples
4. Start integrating WordPress operations into your LSS Ranking System!