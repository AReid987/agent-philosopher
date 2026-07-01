from datetime import datetime
import json
import os
import re
import uuid

class BlogTool:
    """Tool for creating, editing, and publishing blog posts."""
    
    def __init__(self, blog_dir="./content/blog", api_key=None, blog_url=None):
        self.blog_dir = blog_dir
        self.api_key = api_key
        self.blog_url = blog_url
        os.makedirs(blog_dir, exist_ok=True)
    
    def draft_post(self, title, content, tags=None, status="draft"):
        """Create a new blog post draft."""
        post_id = datetime.now().strftime("%Y%m%d%H%M%S")
        slug = self._generate_slug(title)
        
        post = {
            "id": post_id,
            "title": title,
            "slug": slug,
            "content": content,
            "tags": tags or [],
            "status": status,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        filename = f"{self.blog_dir}/{post_id}.json"
        with open(filename, 'w') as f:
            json.dump(post, f, indent=2)
            
        return f"Blog post draft saved with ID: {post_id}"
    
    def edit_post(self, post_id, title=None, content=None, tags=None, status=None):
        """Edit an existing blog post."""
        filename = f"{self.blog_dir}/{post_id}.json"
        if not os.path.exists(filename):
            return f"No blog post found with ID: {post_id}"
            
        with open(filename, 'r') as f:
            post = json.load(f)
        
        if title:
            post["title"] = title
            post["slug"] = self._generate_slug(title)
        if content:
            post["content"] = content
        if tags:
            post["tags"] = tags
        if status:
            post["status"] = status
            
        post["updated_at"] = datetime.now().isoformat()
        
        with open(filename, 'w') as f:
            json.dump(post, f, indent=2)
            
        return f"Blog post updated: {post_id}"
    
    def publish_post(self, post_id):
        """Publish a blog post."""
        filename = f"{self.blog_dir}/{post_id}.json"
        if not os.path.exists(filename):
            return f"No blog post found with ID: {post_id}"
            
        with open(filename, 'r') as f:
            post = json.load(f)
        
        post["status"] = "published"
        post["published_at"] = datetime.now().isoformat()
        
        with open(filename, 'w') as f:
            json.dump(post, f, indent=2)
        
        # If API integration is configured, publish to actual blog
        if self.api_key and self.blog_url:
            # Implementation would depend on the blog platform API
            pass
            
        return f"Blog post published: {post_id}"
    
    def list_posts(self, status=None, limit=10):
        """List blog posts, optionally filtered by status."""
        posts = []
        
        for filename in os.listdir(self.blog_dir):
            if filename.endswith('.json'):
                with open(f"{self.blog_dir}/{filename}", 'r') as f:
                    post = json.load(f)
                    
                if status is None or post.get("status") == status:
                    posts.append(post)
        
        # Sort by created_at (newest first)
        posts.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return posts[:limit]
    
    def get_post(self, post_id):
        """Get a specific blog post by ID."""
        filename = f"{self.blog_dir}/{post_id}.json"
        if not os.path.exists(filename):
            return None
            
        with open(filename, 'r') as f:
            post = json.load(f)
            
        return post
    
    def _generate_slug(self, title):
        """Generate a URL-friendly slug from the title."""
        # Convert to lowercase
        slug = title.lower()
        # Replace spaces with hyphens
        slug = re.sub(r'\s+', '-', slug)
        # Remove special characters
        slug = re.sub(r'[^a-z0-9-]', '', slug)
        # Remove multiple hyphens
        slug = re.sub(r'-+', '-', slug)
        # Remove leading/trailing hyphens
        slug = slug.strip('-')
        
        return slug
