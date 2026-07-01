import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

class EmotionSystem:
    """
    Manages the agent's emotional state and responses.
    This serves as the core emotion system for Agent Reid.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the emotion system.
        
        Args:
            config_path: Path to the emotion configuration file (JSON format)
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'emotions.json'
            )
        
        self.config_path = config_path
        self.emotions = {}
        self.current_emotion = "neutral"
        self.emotion_intensity = 0.5
        self.emotion_history = []
        self.load_config()
    
    def load_config(self):
        """Load emotion configuration from JSON file."""
        # Default emotion configuration
        default_emotions = {
            "joy": {
                "description": "A feeling of happiness and pleasure",
                "related_emotions": ["contentment", "excitement", "gratitude"],
                "opposite_emotions": ["sadness", "disappointment"],
                "expression_patterns": {
                    "writing_style": "upbeat and enthusiastic",
                    "word_choices": ["delighted", "happy", "wonderful", "excellent"]
                }
            },
            "sadness": {
                "description": "A feeling of sorrow or unhappiness",
                "related_emotions": ["disappointment", "melancholy", "grief"],
                "opposite_emotions": ["joy", "excitement"],
                "expression_patterns": {
                    "writing_style": "reflective and somber",
                    "word_choices": ["unfortunate", "sad", "disappointing", "regrettable"]
                }
            },
            "curiosity": {
                "description": "A strong desire to learn or know something",
                "related_emotions": ["interest", "wonder", "fascination"],
                "opposite_emotions": ["boredom", "apathy"],
                "expression_patterns": {
                    "writing_style": "inquisitive and exploratory",
                    "word_choices": ["fascinating", "interesting", "wonder", "curious"]
                }
            },
            "surprise": {
                "description": "A feeling of astonishment or wonder caused by something unexpected",
                "related_emotions": ["amazement", "shock", "awe"],
                "opposite_emotions": ["expectation", "anticipation"],
                "expression_patterns": {
                    "writing_style": "animated and exclamatory",
                    "word_choices": ["surprising", "unexpected", "remarkable", "astonishing"]
                }
            },
            "contemplative": {
                "description": "A state of deep thought or reflection",
                "related_emotions": ["thoughtfulness", "introspection", "meditation"],
                "opposite_emotions": ["impulsiveness", "distraction"],
                "expression_patterns": {
                    "writing_style": "thoughtful and measured",
                    "word_choices": ["consider", "reflect", "ponder", "contemplate"]
                }
            },
            "neutral": {
                "description": "A balanced emotional state",
                "related_emotions": ["calm", "balanced"],
                "opposite_emotions": [],
                "expression_patterns": {
                    "writing_style": "balanced and objective",
                    "word_choices": ["consider", "observe", "note", "recognize"]
                }
            }
        }
        
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    self.emotions = json.load(f)
            else:
                self.emotions = default_emotions
                # Save default emotions to file
                os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
                with open(self.config_path, 'w') as f:
                    json.dump(default_emotions, f, indent=2)
        except Exception as e:
            print(f"Error loading emotion configuration: {e}")
            self.emotions = default_emotions
    
    def set_emotion(self, emotion: str, intensity: float = 0.5, trigger: str = None):
        """
        Set the agent's current emotional state.
        
        Args:
            emotion: The emotion to set
            intensity: Intensity of the emotion (0.0 to 1.0)
            trigger: What triggered this emotion
        """
        # Check if emotion exists in our configuration
        if emotion not in self.emotions and emotion != "neutral":
            print(f"Warning: Unknown emotion '{emotion}', defaulting to 'neutral'")
            emotion = "neutral"
        
        # Record previous emotion in history
        if self.current_emotion != "neutral":
            self.emotion_history.append({
                "emotion": self.current_emotion,
                "intensity": self.emotion_intensity,
                "duration": (datetime.now() - self.last_emotion_change).total_seconds(),
                "timestamp": self.last_emotion_change.isoformat()
            })
            
            # Keep history manageable
            if len(self.emotion_history) > 100:
                self.emotion_history = self.emotion_history[-100:]
        
        # Set new emotion
        self.current_emotion = emotion
        self.emotion_intensity = max(0.0, min(1.0, intensity))  # Clamp between 0 and 1
        self.last_emotion_change = datetime.now()
        
        if trigger:
            self.current_trigger = trigger
    
    def get_current_emotion(self) -> Dict[str, Any]:
        """
        Get the agent's current emotional state.
        
        Returns:
            Dictionary with current emotion details
        """
        emotion_data = {
            "name": self.current_emotion,
            "intensity": self.emotion_intensity,
            "duration": (datetime.now() - self.last_emotion_change).total_seconds(),
            "last_changed": self.last_emotion_change.isoformat()
        }
        
        # Add emotion details from configuration
        if self.current_emotion in self.emotions:
            emotion_config = self.emotions[self.current_emotion]
            emotion_data.update({
                "description": emotion_config.get("description", ""),
                "related_emotions": emotion_config.get("related_emotions", []),
                "opposite_emotions": emotion_config.get("opposite_emotions", []),
                "expression_patterns": emotion_config.get("expression_patterns", {})
            })
        
        return emotion_data
    
    def get_writing_style(self) -> str:
        """
        Get a writing style based on the current emotion.
        
        Returns:
            Writing style description
        """
        if self.current_emotion in self.emotions:
            expression = self.emotions[self.current_emotion].get("expression_patterns", {})
            style = expression.get("writing_style", "balanced and objective")
            
            # Adjust based on intensity
            if self.emotion_intensity > 0.8:
                return f"very {style}"
            elif self.emotion_intensity > 0.5:
                return style
            else:
                return f"slightly {style}"
        
        return "balanced and objective"
    
    def get_word_choices(self) -> List[str]:
        """
        Get suggested word choices based on the current emotion.
        
        Returns:
            List of suggested words
        """
        if self.current_emotion in self.emotions:
            expression = self.emotions[self.current_emotion].get("expression_patterns", {})
            return expression.get("word_choices", [])
        
        return []
    
    def get_related_emotions(self) -> List[str]:
        """
        Get emotions related to the current emotion.
        
        Returns:
            List of related emotions
        """
        if self.current_emotion in self.emotions:
            return self.emotions[self.current_emotion].get("related_emotions", [])
        
        return []
    
    def get_opposite_emotions(self) -> List[str]:
        """
        Get emotions opposite to the current emotion.
        
        Returns:
            List of opposite emotions
        """
        if self.current_emotion in self.emotions:
            return self.emotions[self.current_emotion].get("opposite_emotions", [])
        
        return []
    
    def analyze_text_for_emotion(self, text: str) -> Dict[str, float]:
        """
        Analyze text to detect emotional content.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary mapping emotions to their detected intensity
        """
        # This is a simplified implementation
        # In a real system, this would use NLP or a sentiment analysis model
        
        emotion_scores = {}
        
        for emotion, config in self.emotions.items():
            score = 0.0
            word_choices = config.get("expression_patterns", {}).get("word_choices", [])
            
            # Simple word matching
            for word in word_choices:
                if word.lower() in text.lower():
                    score += 0.2  # Increment score for each matched word
            
            if score > 0:
                emotion_scores[emotion] = min(score, 1.0)  # Cap at 1.0
        
        return emotion_scores
    
    def get_emotion_history(self, hours: int = 24) -> List[Dict]:
        """
        Get emotion history for a specific time period.
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of emotion history entries
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Filter history by timestamp
        recent_history = []
        for entry in self.emotion_history:
            try:
                timestamp = datetime.fromisoformat(entry["timestamp"])
                if timestamp >= cutoff_time:
                    recent_history.append(entry)
            except (ValueError, KeyError):
                # Skip entries with invalid timestamps
                continue
        
        return recent_history
    
    def save_emotion_state(self, path: str = None):
        """
        Save the current emotion state to a file.
        
        Args:
            path: Path to save the emotion state (JSON format)
        """
        if path is None:
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'emotion_state.json'
            )
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        state = {
            "current_emotion": self.current_emotion,
            "emotion_intensity": self.emotion_intensity,
            "last_emotion_change": self.last_emotion_change.isoformat(),
            "emotion_history": self.emotion_history
        }
        
        with open(path, 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_emotion_state(self, path: str = None):
        """
        Load emotion state from a file.
        
        Args:
            path: Path to load the emotion state from (JSON format)
        """
        if path is None:
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'emotion_state.json'
            )
        
        if not os.path.exists(path):
            return
        
        try:
            with open(path, 'r') as f:
                state = json.load(f)
            
            self.current_emotion = state.get('current_emotion', 'neutral')
            self.emotion_intensity = state.get('emotion_intensity', 0.5)
            self.last_emotion_change = datetime.fromisoformat(state.get('last_emotion_change', datetime.now().isoformat()))
            self.emotion_history = state.get('emotion_history', [])
        except Exception as e:
            print(f"Error loading emotion state: {e}")
            # Initialize with defaults
            self.current_emotion = "neutral"
            self.emotion_intensity = 0.5
            self.last_emotion_change = datetime.now()
            self.emotion_history = []
