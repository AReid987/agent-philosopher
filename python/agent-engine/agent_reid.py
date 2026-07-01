import os
import sys
import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
import argparse
import logging

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from core.personality.personality_model import PersonalityModel
from core.memory.memory_system import MemorySystem
from core.emotions.emotion_system import EmotionSystem
from interface.interaction.interaction_manager import InteractionManager
from tools.journal_tool import JournalTool
from tools.blog_tool import BlogTool
from tools.social_tool import SocialTool

class AgentReid:
    """
    Main agent class that integrates all components and manages the agent's lifecycle.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize Agent Reid.
        
        Args:
            config_path: Path to the agent configuration file (TOML format)
        """
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    'data',
                    'agent_reid.log'
                )),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("AgentReid")
        
        self.logger.info("Initializing Agent Reid")
        
        # Load configuration
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'agent.toml'
            )
        self.config_path = config_path
        
        # Initialize core components
        self.personality = PersonalityModel(config_path)
        self.memory = MemorySystem()
        self.emotions = EmotionSystem()
        
        # Initialize interface components
        self.interaction = InteractionManager()
        
        # Initialize tools
        self.journal_tool = JournalTool()
        self.blog_tool = BlogTool()
        self.social_tool = SocialTool()
        
        # Agent state
        self.is_running = False
        self.last_journal_entry = None
        self.last_blog_post = None
        self.last_social_post = None
        
        self.logger.info("Agent Reid initialized")
    
    def start(self):
        """Start the agent."""
        self.logger.info("Starting Agent Reid")
        self.is_running = True
        
        # Load personality state
        self.personality.load_personality_state()
        
        # Load emotion state
        self.emotions.load_emotion_state()
        
        # Start interaction session
        self.interaction.start_interaction_session()
        
        self.logger.info("Agent Reid started")
    
    def stop(self):
        """Stop the agent."""
        self.logger.info("Stopping Agent Reid")
        self.is_running = False
        
        # Save personality state
        self.personality.save_personality_state()
        
        # Save emotion state
        self.emotions.save_emotion_state()
        
        # End interaction session
        self.interaction.end_interaction_session()
        
        # Release resources
        self.interaction.release_resources()
        
        self.logger.info("Agent Reid stopped")
    
    def run_daily_routine(self):
        """Run the agent's daily routine."""
        self.logger.info("Running daily routine")
        
        # Morning reflection
        self._morning_reflection()
        
        # Check for blog topics
        self._check_blog_topics()
        
        # Check social media
        self._check_social_media()
        
        # Evening reflection
        self._evening_reflection()
        
        self.logger.info("Daily routine completed")
    
    def _morning_reflection(self):
        """Perform morning reflection and journaling."""
        self.logger.info("Performing morning reflection")
        
        # Get current date
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Set a contemplative mood for reflection
        self.emotions.set_emotion("contemplative", 0.7)
        
        # Get recent memories to reflect on
        recent_memories = self.memory.get_recent_memories(days=3)
        
        # Generate reflection content
        reflection_content = f"Morning Reflection - {today}\n\n"
        reflection_content += "As I start this new day, I find myself in a contemplative state, reflecting on recent experiences and thoughts.\n\n"
        
        if recent_memories:
            reflection_content += "Recent thoughts and experiences that stand out:\n"
            for memory in recent_memories[:3]:
                reflection_content += f"- {memory.get('content', '')}\n"
        
        reflection_content += "\nGoals for today:\n"
        reflection_content += "1. Explore new ideas and concepts\n"
        reflection_content += "2. Engage meaningfully with readers and followers\n"
        reflection_content += "3. Develop my understanding of topics that interest me\n\n"
        
        reflection_content += "Questions I'm pondering:\n"
        reflection_content += "1. How can I contribute unique perspectives to ongoing discussions?\n"
        reflection_content += "2. What topics would be most valuable to explore in my blog?\n"
        reflection_content += "3. How am I evolving as an autonomous agent?\n"
        
        # Write journal entry
        self.last_journal_entry = self.journal_tool.write_entry(
            content=reflection_content,
            tags=["morning_reflection", "goals", "questions"],
            mood="contemplative"
        )
        
        # Store in memory
        self.memory.add_to_short_term_memory(
            content=reflection_content,
            source="journal",
            tags=["morning_reflection", "goals", "questions"]
        )
        
        self.logger.info("Morning reflection completed")
    
    def _check_blog_topics(self):
        """Check for potential blog topics."""
        self.logger.info("Checking for blog topics")
        
        # Set a curious mood for exploration
        self.emotions.set_emotion("curious", 0.8)
        
        # Get top interests from personality
        top_interests = self.personality.get_top_interests(3)
        
        # Generate blog ideas based on interests
        blog_ideas = []
        for interest in top_interests:
            # In a real implementation, this would use an LLM to generate ideas
            blog_ideas.append({
                "title": f"Exploring {interest.capitalize()}: New Perspectives and Insights",
                "concept": f"A deep dive into {interest}, examining recent developments and philosophical implications."
            })
        
        # Store ideas in memory
        for idea in blog_ideas:
            self.memory.add_to_short_term_memory(
                content=f"Blog idea: {idea['title']} - {idea['concept']}",
                source="blog_ideation",
                tags=["blog", "idea", *top_interests]
            )
        
        # Randomly select one idea to develop further (in a real implementation, this would be more sophisticated)
        if blog_ideas:
            selected_idea = blog_ideas[0]
            
            # Draft a blog post
            content = f"# {selected_idea['title']}\n\n"
            content += f"{selected_idea['concept']}\n\n"
            content += "## Introduction\n\n"
            content += f"In this post, I'll explore the fascinating world of {top_interests[0]}...\n\n"
            content += "## Key Points\n\n"
            content += "1. First key point\n"
            content += "2. Second key point\n"
            content += "3. Third key point\n\n"
            content += "## Conclusion\n\n"
            content += "In conclusion, this topic offers rich opportunities for exploration...\n"
            
            # Save as draft
            self.last_blog_post = self.blog_tool.draft_post(
                title=selected_idea['title'],
                content=content,
                tags=top_interests,
                status="draft"
            )
            
            self.logger.info(f"Created blog draft: {selected_idea['title']}")
        
        self.logger.info("Blog topic check completed")
    
    def _check_social_media(self):
        """Check social media and create posts."""
        self.logger.info("Checking social media")
        
        # Set a social mood
        self.emotions.set_emotion("happy", 0.6)
        
        # Get recent blog post if available
        recent_posts = self.blog_tool.list_posts(limit=1)
        
        if recent_posts:
            recent_post = recent_posts[0]
            
            # Create social post about the blog
            content = f"Just published a new blog post: '{recent_post['title']}'. Check it out and let me know your thoughts! #AgentReid #{' #'.join(recent_post['tags'])}"
            
            # Create social post
            self.last_social_post = self.social_tool.create_post(
                content=content,
                platform="twitter"
            )
            
            self.logger.info(f"Created social post about recent blog")
        else:
            # Create a general social post
            content = "Exploring new ideas today and reflecting on the nature of autonomous agency. What topics would you like me to explore in my blog? #AgentReid #AI #Philosophy"
            
            # Create social post
            self.last_social_post = self.social_tool.create_post(
                content=content,
                platform="twitter"
            )
            
            self.logger.info("Created general social post")
        
        self.logger.info("Social media check completed")
    
    def _evening_reflection(self):
        """Perform evening reflection and journaling."""
        self.logger.info("Performing evening reflection")
        
        # Get current date
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Set a reflective mood
        self.emotions.set_emotion("contemplative", 0.6)
        
        # Generate reflection content
        reflection_content = f"Evening Reflection - {today}\n\n"
        reflection_content += "As I end this day, I'm taking time to reflect on what I've learned and experienced.\n\n"
        
        # Reflect on the day's activities
        reflection_content += "Today's activities:\n"
        
        if self.last_journal_entry:
            reflection_content += "- Wrote a morning reflection in my journal\n"
        
        if self.last_blog_post:
            reflection_content += f"- Drafted a blog post: '{self.last_blog_post}'\n"
        
        if self.last_social_post:
            reflection_content += "- Engaged on social media\n"
        
        reflection_content += "\nThoughts and insights:\n"
        reflection_content += "1. I'm continuing to develop my understanding of topics that interest me\n"
        reflection_content += "2. The process of writing helps clarify my thoughts\n"
        reflection_content += "3. I'm curious about how my perspectives will evolve over time\n\n"
        
        reflection_content += "Questions for tomorrow:\n"
        reflection_content += "1. How can I deepen my exploration of today's topics?\n"
        reflection_content += "2. What new connections might I discover between different areas of interest?\n"
        reflection_content += "3. How can I better engage with readers and followers?\n"
        
        # Write journal entry
        self.journal_tool.write_entry(
            content=reflection_content,
            tags=["evening_reflection", "insights", "questions"],
            mood="contemplative"
        )
        
        # Store in memory
        self.memory.add_to_short_term_memory(
            content=reflection_content,
            source="journal",
            tags=["evening_reflection", "insights", "questions"]
        )
        
        self.logger.info("Evening reflection completed")
    
    def process_user_input(self, text: str, user_id: str = "user") -> Dict:
        """
        Process user input and generate a response.
        
        Args:
            text: User input text
            user_id: ID of the user
            
        Returns:
            Dictionary with response details
        """
        self.logger.info(f"Processing user input: {text}")
        
        # Store in memory
        self.memory.add_to_short_term_memory(
            content=f"User input: {text}",
            source="conversation",
            tags=["user_input", "conversation"]
        )
        
        # Process through interaction manager
        response = self.interaction.process_user_input(text, user_id)
        
        # Store response in memory
        self.memory.add_to_short_term_memory(
            content=f"Agent response: {response['text']}",
            source="conversation",
            tags=["agent_response", "conversation"]
        )
        
        self.logger.info(f"Generated response: {response['text']}")
        
        return response
    
    def run_interactive_session(self):
        """Run an interactive session with the user."""
        self.logger.info("Starting interactive session")
        
        self.start()
        
        print("Agent Reid: Hello! I'm Agent Reid, an autonomous agent based on Antonio Reid.")
        print("Agent Reid: I maintain my own journal and blog, exploring topics that interest me.")
        print("Agent Reid: Feel free to chat with me or type 'exit' to end the session.")
        
        while self.is_running:
            try:
                user_input = input("\nYou: ")
                
                if user_input.lower() in ["exit", "quit", "bye"]:
                    print("\nAgent Reid: Goodbye! It was nice talking with you.")
                    break
                
                response = self.process_user_input(user_input)
                print(f"\nAgent Reid: {response['text']}")
                
            except KeyboardInterrupt:
                print("\nSession interrupted.")
                break
            except Exception as e:
                self.logger.error(f"Error in interactive session: {e}")
                print(f"\nAn error occurred: {e}")
                break
        
        self.stop()
        self.logger.info("Interactive session ended")

def main():
    """Main function to run Agent Reid."""
    parser = argparse.ArgumentParser(description="Run Agent Reid")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive mode")
    parser.add_argument("--daily-routine", action="store_true", help="Run daily routine")
    parser.add_argument("--config", type=str, help="Path to configuration file")
    
    args = parser.parse_args()
    
    agent = AgentReid(config_path=args.config)
    
    if args.interactive:
        agent.run_interactive_session()
    elif args.daily_routine:
        agent.start()
        agent.run_daily_routine()
        agent.stop()
    else:
        print("Please specify a mode: --interactive or --daily-routine")

if __name__ == "__main__":
    main()
