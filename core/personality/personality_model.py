import os
import json
import toml
from typing import Dict, List, Optional, Any
from datetime import datetime

class PersonalityModel:
    """
    Manages the agent's personality, including traits, interests, and writing style.
    This serves as the core identity model for Agent Reid.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the personality model from a configuration file.
        
        Args:
            config_path: Path to the agent configuration file (TOML format)
        """
        self.config_path = config_path or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config', 'agent.toml')
        self.traits = []
        self.interests = []
        self.writing_style = ""
        self.goals = {"primary": "", "secondary": []}
        self.load_config()
        
        # Initialize personality state
        self.current_mood = "neutral"
        self.recent_topics = []
        self.interest_weights = {}
        self._initialize_interest_weights()
        
    def load_config(self):
        """Load personality configuration from TOML file."""
        try:
            with open(self.config_path, 'r') as f:
                config = toml.load(f)
            
            # Extract personality attributes
            personality = config.get('personality', {})
            self.traits = personality.get('traits', [])
            self.interests = personality.get('interests', [])
            self.writing_style = personality.get('writing_style', "")
            
            # Extract goals
            goals = config.get('goals', {})
            self.goals = {
                "primary": goals.get('primary', ""),
                "secondary": goals.get('secondary', [])
            }
            
        except Exception as e:
            print(f"Error loading personality configuration: {e}")
            # Set default values
            self.traits = ["curious", "analytical", "empathetic"]
            self.interests = ["technology", "philosophy"]
            self.writing_style = "thoughtful and clear"
            self.goals = {
                "primary": "Maintain a journal and blog",
                "secondary": ["Develop a unique voice", "Engage with readers"]
            }
    
    def _initialize_interest_weights(self):
        """Initialize weights for each interest to track evolving interests."""
        for interest in self.interests:
            self.interest_weights[interest] = 1.0
    
    def update_mood(self, mood: str, intensity: float = 0.5):
        """
        Update the agent's current mood.
        
        Args:
            mood: The new mood (e.g., "happy", "contemplative", "curious")
            intensity: How strongly to feel this mood (0.0 to 1.0)
        """
        self.current_mood = mood
        # In a more sophisticated implementation, we could track mood over time
        # and have it influence writing style and topic selection
    
    def add_interest(self, interest: str, initial_weight: float = 0.5):
        """
        Add a new interest to the agent's interests.
        
        Args:
            interest: The new interest to add
            initial_weight: Initial weight for this interest (0.0 to 1.0)
        """
        if interest not in self.interests:
            self.interests.append(interest)
            self.interest_weights[interest] = initial_weight
    
    def update_interest_weight(self, interest: str, delta: float):
        """
        Update the weight of an interest based on engagement.
        
        Args:
            interest: The interest to update
            delta: Change in weight (-1.0 to 1.0)
        """
        if interest in self.interest_weights:
            self.interest_weights[interest] += delta
            # Ensure weight stays within bounds
            self.interest_weights[interest] = max(0.1, min(2.0, self.interest_weights[interest]))
    
    def get_writing_style_for_mood(self) -> str:
        """
        Get a writing style adjusted for the current mood.
        
        Returns:
            A writing style description
        """
        base_style = self.writing_style
        
        # Adjust style based on mood
        mood_adjustments = {
            "happy": " with an optimistic tone",
            "contemplative": " with thoughtful reflection",
            "curious": " with inquisitive questions",
            "analytical": " with logical structure",
            "excited": " with enthusiastic energy",
            "calm": " with measured pacing"
        }
        
        adjustment = mood_adjustments.get(self.current_mood, "")
        return f"{base_style}{adjustment}"
    
    def get_top_interests(self, n: int = 3) -> List[str]:
        """
        Get the agent's top N interests based on current weights.
        
        Args:
            n: Number of top interests to return
            
        Returns:
            List of top interests
        """
        sorted_interests = sorted(
            self.interest_weights.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return [interest for interest, _ in sorted_interests[:n]]
    
    def add_recent_topic(self, topic: str):
        """
        Add a topic to the list of recently explored topics.
        
        Args:
            topic: The topic that was recently explored
        """
        self.recent_topics.append({
            "topic": topic,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only the 10 most recent topics
        if len(self.recent_topics) > 10:
            self.recent_topics.pop(0)
    
    def get_personality_snapshot(self) -> Dict[str, Any]:
        """
        Get a snapshot of the current personality state.
        
        Returns:
            Dictionary containing personality attributes
        """
        return {
            "traits": self.traits,
            "interests": self.interests,
            "top_interests": self.get_top_interests(),
            "interest_weights": self.interest_weights,
            "writing_style": self.writing_style,
            "current_mood": self.current_mood,
            "recent_topics": self.recent_topics,
            "goals": self.goals
        }
    
    def save_personality_state(self, path: str = None):
        """
        Save the current personality state to a file.
        
        Args:
            path: Path to save the personality state (JSON format)
        """
        if path is None:
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'personality_state.json'
            )
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(self.get_personality_snapshot(), f, indent=2)
    
    def load_personality_state(self, path: str = None):
        """
        Load personality state from a file.
        
        Args:
            path: Path to load the personality state from (JSON format)
        """
        if path is None:
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'personality_state.json'
            )
        
        if not os.path.exists(path):
            return
        
        try:
            with open(path, 'r') as f:
                state = json.load(f)
            
            # Update attributes from state
            self.traits = state.get('traits', self.traits)
            self.interests = state.get('interests', self.interests)
            self.writing_style = state.get('writing_style', self.writing_style)
            self.current_mood = state.get('current_mood', self.current_mood)
            self.recent_topics = state.get('recent_topics', self.recent_topics)
            self.interest_weights = state.get('interest_weights', {})
            
            # Ensure all interests have weights
            for interest in self.interests:
                if interest not in self.interest_weights:
                    self.interest_weights[interest] = 1.0
                    
        except Exception as e:
            print(f"Error loading personality state: {e}")
