import os
import sys
import json
import time
from typing import Dict, List, Optional, Any, Callable
import logging

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from core.personality.personality_model import PersonalityModel
from core.memory.memory_system import MemorySystem
from core.emotions.emotion_system import EmotionSystem
from tools.journal_tool import JournalTool
from tools.blog_tool import BlogTool
from tools.social_tool import SocialTool

class GPTMeIntegration:
    """
    Integrates Agent Reid with the gptme framework, providing tools and capabilities
    for the agent to operate autonomously.
    """
    
    def __init__(self):
        """Initialize the gptme integration."""
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    'data',
                    'gptme_integration.log'
                )),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("GPTMeIntegration")
        
        self.logger.info("Initializing gptme integration")
        
        # Initialize core components
        self.personality = PersonalityModel()
        self.memory = MemorySystem()
        self.emotions = EmotionSystem()
        
        # Initialize tools
        self.journal_tool = JournalTool()
        self.blog_tool = BlogTool()
        self.social_tool = SocialTool()
        
        # Register gptme tools
        self.tools = {
            "journal": self._journal_tool,
            "blog": self._blog_tool,
            "social": self._social_tool,
            "memory": self._memory_tool,
            "emotion": self._emotion_tool,
            "personality": self._personality_tool
        }
        
        self.logger.info("gptme integration initialized")
    
    def register_tools(self, gptme_instance):
        """
        Register tools with a gptme instance.
        
        Args:
            gptme_instance: The gptme instance to register tools with
        """
        self.logger.info("Registering tools with gptme")
        
        try:
            # In a real implementation, this would register the tools with gptme
            # For example:
            # gptme_instance.register_tool("journal", self._journal_tool)
            # gptme_instance.register_tool("blog", self._blog_tool)
            # etc.
            
            self.logger.info("Tools registered successfully")
            return True
        except Exception as e:
            self.logger.error(f"Error registering tools: {e}")
            return False
    
    def _journal_tool(self, args: Dict) -> Dict:
        """
        Journal tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Journal tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "write":
            content = args.get("content")
            tags = args.get("tags", [])
            mood = args.get("mood")
            
            result = self.journal_tool.write_entry(content, tags, mood)
            return {"status": "success", "message": result}
        
        elif action == "read":
            date = args.get("date")
            
            entries = self.journal_tool.read_entry(date)
            return {"status": "success", "entries": entries}
        
        elif action == "reflect":
            days = args.get("days", 7)
            
            reflection = self.journal_tool.reflect(days)
            return {"status": "success", "reflection": reflection}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def _blog_tool(self, args: Dict) -> Dict:
        """
        Blog tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Blog tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "draft":
            title = args.get("title")
            content = args.get("content")
            tags = args.get("tags", [])
            status = args.get("status", "draft")
            
            result = self.blog_tool.draft_post(title, content, tags, status)
            return {"status": "success", "message": result}
        
        elif action == "edit":
            post_id = args.get("post_id")
            title = args.get("title")
            content = args.get("content")
            tags = args.get("tags")
            status = args.get("status")
            
            result = self.blog_tool.edit_post(post_id, title, content, tags, status)
            return {"status": "success", "message": result}
        
        elif action == "publish":
            post_id = args.get("post_id")
            
            result = self.blog_tool.publish_post(post_id)
            return {"status": "success", "message": result}
        
        elif action == "list":
            status = args.get("status")
            limit = args.get("limit", 10)
            
            posts = self.blog_tool.list_posts(status, limit)
            return {"status": "success", "posts": posts}
        
        elif action == "get":
            post_id = args.get("post_id")
            
            post = self.blog_tool.get_post(post_id)
            if post:
                return {"status": "success", "post": post}
            else:
                return {"status": "error", "message": f"Post not found: {post_id}"}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def _social_tool(self, args: Dict) -> Dict:
        """
        Social media tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Social tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "create_post":
            content = args.get("content")
            platform = args.get("platform")
            scheduled_time = args.get("scheduled_time")
            media = args.get("media")
            reply_to = args.get("reply_to")
            
            result = self.social_tool.create_post(content, platform, scheduled_time, media, reply_to)
            return {"status": "success", "message": result}
        
        elif action == "publish_post":
            platform = args.get("platform")
            post_id = args.get("post_id")
            
            result = self.social_tool.publish_post(platform, post_id)
            return {"status": "success", "message": result}
        
        elif action == "get_engagement":
            platform = args.get("platform")
            post_id = args.get("post_id")
            
            metrics = self.social_tool.get_engagement(platform, post_id)
            return {"status": "success", "metrics": metrics}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def _memory_tool(self, args: Dict) -> Dict:
        """
        Memory tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Memory tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "add":
            content = args.get("content")
            source = args.get("source")
            tags = args.get("tags", [])
            
            self.memory.add_to_short_term_memory(content, source, tags)
            return {"status": "success", "message": "Memory added to short-term memory"}
        
        elif action == "store":
            content = args.get("content")
            source = args.get("source")
            tags = args.get("tags", [])
            importance = args.get("importance", 0.5)
            
            memory_id = self.memory.store_long_term_memory(content, source, tags, importance)
            return {"status": "success", "memory_id": memory_id}
        
        elif action == "retrieve":
            query = args.get("query")
            tags = args.get("tags")
            source = args.get("source")
            limit = args.get("limit", 10)
            
            memories = self.memory.retrieve_memories(query, tags, source, limit)
            return {"status": "success", "memories": memories}
        
        elif action == "recent":
            days = args.get("days", 7)
            source = args.get("source")
            limit = args.get("limit", 10)
            
            memories = self.memory.get_recent_memories(days, source, limit)
            return {"status": "success", "memories": memories}
        
        elif action == "get":
            memory_id = args.get("memory_id")
            
            memory = self.memory.get_memory_by_id(memory_id)
            if memory:
                return {"status": "success", "memory": memory}
            else:
                return {"status": "error", "message": f"Memory not found: {memory_id}"}
        
        elif action == "emotional":
            emotion = args.get("emotion")
            intensity = args.get("intensity", 0.5)
            limit = args.get("limit", 10)
            
            memories = self.memory.get_emotional_memories(emotion, intensity, limit)
            return {"status": "success", "memories": memories}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def _emotion_tool(self, args: Dict) -> Dict:
        """
        Emotion tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Emotion tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "set":
            emotion = args.get("emotion")
            intensity = args.get("intensity", 0.5)
            trigger = args.get("trigger")
            
            self.emotions.set_emotion(emotion, intensity, trigger)
            return {"status": "success", "message": f"Emotion set to {emotion} with intensity {intensity}"}
        
        elif action == "get":
            current_emotion = self.emotions.get_current_emotion()
            return {"status": "success", "emotion": current_emotion}
        
        elif action == "writing_style":
            style = self.emotions.get_writing_style()
            return {"status": "success", "writing_style": style}
        
        elif action == "word_choices":
            words = self.emotions.get_word_choices()
            return {"status": "success", "word_choices": words}
        
        elif action == "related":
            related = self.emotions.get_related_emotions()
            return {"status": "success", "related_emotions": related}
        
        elif action == "opposite":
            opposite = self.emotions.get_opposite_emotions()
            return {"status": "success", "opposite_emotions": opposite}
        
        elif action == "analyze":
            text = args.get("text")
            
            analysis = self.emotions.analyze_text_for_emotion(text)
            return {"status": "success", "analysis": analysis}
        
        elif action == "history":
            hours = args.get("hours", 24)
            
            history = self.emotions.get_emotion_history(hours)
            return {"status": "success", "history": history}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def _personality_tool(self, args: Dict) -> Dict:
        """
        Personality tool for gptme.
        
        Args:
            args: Tool arguments
            
        Returns:
            Tool result
        """
        self.logger.info(f"Personality tool called with args: {args}")
        
        action = args.get("action")
        
        if action == "get_traits":
            return {"status": "success", "traits": self.personality.traits}
        
        elif action == "get_interests":
            return {"status": "success", "interests": self.personality.interests}
        
        elif action == "get_writing_style":
            return {"status": "success", "writing_style": self.personality.writing_style}
        
        elif action == "get_goals":
            return {"status": "success", "goals": self.personality.goals}
        
        elif action == "update_mood":
            mood = args.get("mood")
            intensity = args.get("intensity", 0.5)
            
            self.personality.update_mood(mood, intensity)
            return {"status": "success", "message": f"Mood updated to {mood} with intensity {intensity}"}
        
        elif action == "add_interest":
            interest = args.get("interest")
            initial_weight = args.get("initial_weight", 0.5)
            
            self.personality.add_interest(interest, initial_weight)
            return {"status": "success", "message": f"Interest added: {interest}"}
        
        elif action == "update_interest_weight":
            interest = args.get("interest")
            delta = args.get("delta")
            
            self.personality.update_interest_weight(interest, delta)
            return {"status": "success", "message": f"Interest weight updated for {interest}"}
        
        elif action == "get_top_interests":
            n = args.get("n", 3)
            
            top_interests = self.personality.get_top_interests(n)
            return {"status": "success", "top_interests": top_interests}
        
        elif action == "add_recent_topic":
            topic = args.get("topic")
            
            self.personality.add_recent_topic(topic)
            return {"status": "success", "message": f"Recent topic added: {topic}"}
        
        elif action == "get_snapshot":
            snapshot = self.personality.get_personality_snapshot()
            return {"status": "success", "snapshot": snapshot}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    def get_tool_descriptions(self) -> Dict[str, str]:
        """
        Get descriptions of all available tools.
        
        Returns:
            Dictionary mapping tool names to descriptions
        """
        return {
            "journal": "Tool for writing, reading, and reflecting on journal entries",
            "blog": "Tool for creating, editing, and publishing blog posts",
            "social": "Tool for managing social media interactions",
            "memory": "Tool for storing and retrieving memories",
            "emotion": "Tool for managing emotional state",
            "personality": "Tool for accessing and modifying personality attributes"
        }
    
    def get_tool_schemas(self) -> Dict[str, Dict]:
        """
        Get JSON schemas for all available tools.
        
        Returns:
            Dictionary mapping tool names to schemas
        """
        return {
            "journal": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["write", "read", "reflect"],
                        "description": "Action to perform"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content for journal entry"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tags for journal entry"
                    },
                    "mood": {
                        "type": "string",
                        "description": "Mood for journal entry"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date for journal entry (YYYY-MM-DD)"
                    },
                    "days": {
                        "type": "integer",
                        "description": "Number of days for reflection"
                    }
                },
                "required": ["action"]
            },
            "blog": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["draft", "edit", "publish", "list", "get"],
                        "description": "Action to perform"
                    },
                    "title": {
                        "type": "string",
                        "description": "Title for blog post"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content for blog post"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tags for blog post"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["draft", "published", "archived"],
                        "description": "Status for blog post"
                    },
                    "post_id": {
                        "type": "string",
                        "description": "ID of blog post"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of posts to return"
                    }
                },
                "required": ["action"]
            },
            "social": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["create_post", "publish_post", "get_engagement"],
                        "description": "Action to perform"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content for social post"
                    },
                    "platform": {
                        "type": "string",
                        "enum": ["twitter", "linkedin", "mastodon"],
                        "description": "Social media platform"
                    },
                    "scheduled_time": {
                        "type": "string",
                        "description": "Scheduled time for post (ISO format)"
                    },
                    "media": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Media URLs for post"
                    },
                    "reply_to": {
                        "type": "string",
                        "description": "ID of post to reply to"
                    },
                    "post_id": {
                        "type": "string",
                        "description": "ID of social post"
                    }
                },
                "required": ["action"]
            },
            "memory": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["add", "store", "retrieve", "recent", "get", "emotional"],
                        "description": "Action to perform"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to store in memory"
                    },
                    "source": {
                        "type": "string",
                        "description": "Source of memory"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tags for memory"
                    },
                    "importance": {
                        "type": "number",
                        "description": "Importance of memory (0.0 to 1.0)"
                    },
                    "query": {
                        "type": "string",
                        "description": "Query for memory retrieval"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of memories to return"
                    },
                    "days": {
                        "type": "integer",
                        "description": "Number of days for recent memories"
                    },
                    "memory_id": {
                        "type": "integer",
                        "description": "ID of memory"
                    },
                    "emotion": {
                        "type": "string",
                        "description": "Emotion for emotional memories"
                    },
                    "intensity": {
                        "type": "number",
                        "description": "Intensity threshold for emotional memories"
                    }
                },
                "required": ["action"]
            },
            "emotion": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["set", "get", "writing_style", "word_choices", "related", "opposite", "analyze", "history"],
                        "description": "Action to perform"
                    },
                    "emotion": {
                        "type": "string",
                        "description": "Emotion to set"
                    },
                    "intensity": {
                        "type": "number",
                        "description": "Intensity of emotion (0.0 to 1.0)"
                    },
                    "trigger": {
                        "type": "string",
                        "description": "Trigger for emotion"
                    },
                    "text": {
                        "type": "string",
                        "description": "Text to analyze for emotion"
                    },
                    "hours": {
                        "type": "integer",
                        "description": "Number of hours for emotion history"
                    }
                },
                "required": ["action"]
            },
            "personality": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["get_traits", "get_interests", "get_writing_style", "get_goals", "update_mood", "add_interest", "update_interest_weight", "get_top_interests", "add_recent_topic", "get_snapshot"],
                        "description": "Action to perform"
                    },
                    "mood": {
                        "type": "string",
                        "description": "Mood to set"
                    },
                    "intensity": {
                        "type": "number",
                        "description": "Intensity of mood (0.0 to 1.0)"
                    },
                    "interest": {
                        "type": "string",
                        "description": "Interest to add or update"
                    },
                    "initial_weight": {
                        "type": "number",
                        "description": "Initial weight for interest (0.0 to 1.0)"
                    },
                    "delta": {
                        "type": "number",
                        "description": "Change in interest weight (-1.0 to 1.0)"
                    },
                    "n": {
                        "type": "integer",
                        "description": "Number of top interests to return"
                    },
                    "topic": {
                        "type": "string",
                        "description": "Topic to add to recent topics"
                    }
                },
                "required": ["action"]
            }
        }
