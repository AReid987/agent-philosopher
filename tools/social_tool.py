from datetime import datetime
import json
import os
import requests

class SocialTool:
    """Tool for managing social media interactions."""
    
    def __init__(self, social_dir="./content/social", api_keys=None):
        self.social_dir = social_dir
        self.api_keys = api_keys or {}
        os.makedirs(social_dir, exist_ok=True)
        
        # Create platform-specific directories
        for platform in ["twitter", "linkedin", "mastodon"]:
            os.makedirs(f"{social_dir}/{platform}", exist_ok=True)
    
    def create_post(self, content, platform, scheduled_time=None, media=None, reply_to=None):
        """Create a social media post."""
        post_id = datetime.now().strftime("%Y%m%d%H%M%S")
        
        post = {
            "id": post_id,
            "content": content,
            "platform": platform,
            "scheduled_time": scheduled_time,
            "media": media,
            "reply_to": reply_to,
            "status": "draft",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        platform_dir = f"{self.social_dir}/{platform}"
        filename = f"{platform_dir}/{post_id}.json"
        
        with open(filename, 'w') as f:
            json.dump(post, f, indent=2)
            
        return f"Social media post created for {platform} with ID: {post_id}"
    
    def publish_post(self, platform, post_id):
        """Publish a social media post."""
        platform_dir = f"{self.social_dir}/{platform}"
        filename = f"{platform_dir}/{post_id}.json"
        
        if not os.path.exists(filename):
            return f"No post found with ID: {post_id} for platform: {platform}"
            
        with open(filename, 'r') as f:
            post = json.load(f)
        
        # Update post status
        post["status"] = "published"
        post["published_at"] = datetime.now().isoformat()
        
        with open(filename, 'w') as f:
            json.dump(post, f, indent=2)
        
        # If API keys are configured, publish to actual platform
        if platform in self.api_keys:
            result = self._publish_to_platform(platform, post)
            if result.get("success"):
                post["platform_id"] = result.get("platform_id")
                with open(filename, 'w') as f:
                    json.dump(post, f, indent=2)
                return f"Post published to {platform} with platform ID: {result.get('platform_id')}"
            else:
                return f"Failed to publish to {platform}: {result.get('error')}"
                
        return f"Post marked as published (API not configured): {post_id}"
    
    def get_engagement(self, platform, post_id):
        """Get engagement metrics for a published post."""
        platform_dir = f"{self.social_dir}/{platform}"
        filename = f"{platform_dir}/{post_id}.json"
        
        if not os.path.exists(filename):
            return f"No post found with ID: {post_id} for platform: {platform}"
            
        with open(filename, 'r') as f:
            post = json.load(f)
        
        if post.get("status") != "published" or not post.get("platform_id"):
            return f"Post is not published or lacks platform ID: {post_id}"
        
        # If API keys are configured, get metrics from actual platform
        if platform in self.api_keys:
            metrics = self._get_platform_metrics(platform, post.get("platform_id"))
            
            # Update post with latest metrics
            post["metrics"] = metrics
            post["metrics_updated_at"] = datetime.now().isoformat()
            
            with open(filename, 'w') as f:
                json.dump(post, f, indent=2)
                
            return metrics
        
        return "API not configured for engagement metrics"
    
    def _publish_to_platform(self, platform, post):
        """Publish post to the actual social media platform."""
        # This would integrate with platform-specific APIs
        # For now, we'll just return a mock response
        return {
            "success": True,
            "platform_id": f"mock_{platform}_id_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        }
    
    def _get_platform_metrics(self, platform, platform_id):
        """Get engagement metrics from the actual social media platform."""
        # This would integrate with platform-specific APIs
        # For now, we'll just return mock metrics
        return {
            "likes": 0,
            "shares": 0,
            "comments": 0,
            "views": 0
        }
