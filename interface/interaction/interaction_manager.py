import os
import json
import time
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime

from interface.avatar.ready_player_me.avatar_generator import ReadyPlayerMeAvatarGenerator
from interface.avatar.agora.avatar_interaction import AgoraAvatarInteraction
from interface.voice.voice_factory import VoiceFactory
from core.personality.personality_model import PersonalityModel
from core.emotions.emotion_system import EmotionSystem

class InteractionManager:
    """
    Manages interactions between Agent Reid and users, coordinating avatar,
    voice, and emotional responses.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the interaction manager.
        
        Args:
            config_path: Path to the interaction configuration file (JSON format)
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'interaction.json'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
        
        # Initialize components
        self.avatar_generator = None
        self.avatar_interaction = None
        self.voice_synthesizer = None
        self.personality_model = None
        self.emotion_system = None
        
        # Interaction state
        self.is_interacting = False
        self.current_session_id = None
        self.interaction_history = []
        
        # Initialize components if enabled
        self._initialize_components()
    
    def _load_config(self) -> Dict:
        """Load interaction configuration from JSON file."""
        default_config = {
            "avatar": {
                "enabled": True,
                "service": "ready_player_me",
                "model_path": None
            },
            "voice": {
                "enabled": True,
                "service": "elevenlabs",
                "voice_id": None
            },
            "real_time_interaction": {
                "enabled": False,
                "service": "agora",
                "channel": "agent_reid_channel"
            },
            "response_generation": {
                "max_delay_seconds": 2.0,
                "typing_indicator": True,
                "thinking_animation": True
            },
            "logging": {
                "enabled": True,
                "log_interactions": True,
                "log_emotions": True
            }
        }
        
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            else:
                # Save default config
                os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
                with open(self.config_path, 'w') as f:
                    json.dump(default_config, f, indent=2)
                return default_config
        except Exception as e:
            print(f"Error loading interaction configuration: {e}")
            return default_config
    
    def _initialize_components(self):
        """Initialize all interaction components."""
        # Initialize personality model
        self.personality_model = PersonalityModel()
        
        # Initialize emotion system
        self.emotion_system = EmotionSystem()
        
        # Initialize avatar generator if enabled
        if self.config["avatar"]["enabled"]:
            try:
                self.avatar_generator = ReadyPlayerMeAvatarGenerator()
                print("Avatar generator initialized")
            except Exception as e:
                print(f"Error initializing avatar generator: {e}")
        
        # Initialize avatar interaction if enabled
        if self.config["real_time_interaction"]["enabled"]:
            try:
                self.avatar_interaction = AgoraAvatarInteraction()
                self.avatar_interaction.initialize()
                print("Avatar interaction initialized")
            except Exception as e:
                print(f"Error initializing avatar interaction: {e}")
        
        # Initialize voice synthesizer if enabled
        if self.config["voice"]["enabled"]:
            try:
                voice_factory = VoiceFactory()
                self.voice_synthesizer = voice_factory.create_synthesizer(
                    engine=self.config["voice"].get("service")
                )
                print("Voice synthesizer initialized")
            except Exception as e:
                print(f"Error initializing voice synthesizer: {e}")
    
    def start_interaction_session(self) -> str:
        """
        Start a new interaction session.
        
        Returns:
            Session ID
        """
        self.current_session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.is_interacting = True
        
        # Log session start
        self._log_interaction_event("session_start", {
            "session_id": self.current_session_id,
            "timestamp": datetime.now().isoformat()
        })
        
        # Join real-time channel if enabled
        if self.config["real_time_interaction"]["enabled"] and self.avatar_interaction:
            channel = self.config["real_time_interaction"]["channel"]
            self.avatar_interaction.join_channel(channel)
        
        # Set initial emotion
        if self.emotion_system:
            self.emotion_system.set_emotion("neutral")
        
        return self.current_session_id
    
    def end_interaction_session(self):
        """End the current interaction session."""
        if not self.is_interacting:
            return
        
        # Log session end
        self._log_interaction_event("session_end", {
            "session_id": self.current_session_id,
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": (datetime.now() - datetime.fromisoformat(self.interaction_history[-1]["timestamp"])).total_seconds()
        })
        
        # Leave real-time channel if enabled
        if self.config["real_time_interaction"]["enabled"] and self.avatar_interaction:
            self.avatar_interaction.leave_channel()
        
        self.is_interacting = False
    
    def process_user_input(self, text: str, user_id: str = "user") -> Dict:
        """
        Process user input and generate a response.
        
        Args:
            text: User input text
            user_id: ID of the user
            
        Returns:
            Dictionary with response details
        """
        if not self.is_interacting:
            self.start_interaction_session()
        
        # Log user input
        self._log_interaction_event("user_input", {
            "user_id": user_id,
            "text": text,
            "timestamp": datetime.now().isoformat()
        })
        
        # Analyze emotional content
        if self.emotion_system:
            emotion_scores = self.emotion_system.analyze_text_for_emotion(text)
            if emotion_scores:
                # Find the strongest emotion
                strongest_emotion = max(emotion_scores.items(), key=lambda x: x[1])
                if strongest_emotion[1] > 0.5:  # Only if the emotion is strong enough
                    self.emotion_system.set_emotion(strongest_emotion[0], strongest_emotion[1])
        
        # Generate response (this would be replaced with actual NLP/LLM processing)
        response_text = self._generate_response(text)
        
        # Synthesize speech if enabled
        audio_path = None
        if self.config["voice"]["enabled"] and self.voice_synthesizer:
            current_emotion = self.emotion_system.current_emotion if self.emotion_system else "neutral"
            audio_path = self.voice_synthesizer.synthesize_speech(response_text, emotion=current_emotion)
        
        # Update avatar expression if enabled
        if self.config["avatar"]["enabled"] and self.avatar_interaction:
            current_emotion = self.emotion_system.current_emotion if self.emotion_system else "neutral"
            self.avatar_interaction.set_facial_expression(current_emotion)
            
            # Start voice animation if speech was synthesized
            if audio_path:
                self.avatar_interaction.start_voice_animation()
        
        # Log agent response
        response_data = {
            "text": response_text,
            "audio_path": audio_path,
            "emotion": self.emotion_system.current_emotion if self.emotion_system else "neutral",
            "timestamp": datetime.now().isoformat()
        }
        
        self._log_interaction_event("agent_response", response_data)
        
        return response_data
    
    def _generate_response(self, user_input: str) -> str:
        """
        Generate a response to user input.
        
        Args:
            user_input: User input text
            
        Returns:
            Generated response text
        """
        # This is a placeholder for actual NLP/LLM processing
        # In a real implementation, this would call the agent's language model
        
        # Simulate thinking/processing time
        time.sleep(min(len(user_input) * 0.01, self.config["response_generation"]["max_delay_seconds"]))
        
        # Get writing style based on current emotion
        writing_style = "neutral"
        if self.emotion_system:
            writing_style = self.emotion_system.get_writing_style()
        
        # Simple response generation
        if "hello" in user_input.lower() or "hi" in user_input.lower():
            return f"Hello! I'm Agent Reid. How can I help you today? I'm feeling {self.emotion_system.current_emotion if self.emotion_system else 'neutral'} at the moment."
        elif "how are you" in user_input.lower():
            return f"I'm doing well, thank you for asking! I'm currently feeling {self.emotion_system.current_emotion if self.emotion_system else 'neutral'}. How about you?"
        elif "bye" in user_input.lower() or "goodbye" in user_input.lower():
            return "Goodbye! It was nice talking with you. Feel free to chat again anytime."
        else:
            return f"I understand you're asking about '{user_input}'. Let me think about that... As an autonomous agent, I'm still learning and evolving. Could you provide more details about what you'd like to know?"
    
    def set_emotion(self, emotion: str, intensity: float = 0.5):
        """
        Set the agent's emotional state.
        
        Args:
            emotion: Emotion to set
            intensity: Intensity of the emotion (0.0 to 1.0)
        """
        if not self.emotion_system:
            return
        
        self.emotion_system.set_emotion(emotion, intensity)
        
        # Update avatar expression if enabled
        if self.config["avatar"]["enabled"] and self.avatar_interaction:
            self.avatar_interaction.set_facial_expression(emotion)
        
        # Log emotion change
        self._log_interaction_event("emotion_change", {
            "emotion": emotion,
            "intensity": intensity,
            "timestamp": datetime.now().isoformat()
        })
    
    def speak_text(self, text: str, emotion: str = None) -> str:
        """
        Synthesize speech for the given text.
        
        Args:
            text: Text to speak
            emotion: Emotion to express (uses current emotion if None)
            
        Returns:
            Path to the generated audio file
        """
        if not self.config["voice"]["enabled"] or not self.voice_synthesizer:
            return None
        
        # Use current emotion if none specified
        if emotion is None and self.emotion_system:
            emotion = self.emotion_system.current_emotion
        
        # Synthesize speech
        audio_path = self.voice_synthesizer.synthesize_speech(text, emotion=emotion)
        
        # Start voice animation if enabled
        if self.config["avatar"]["enabled"] and self.avatar_interaction:
            self.avatar_interaction.start_voice_animation()
        
        return audio_path
    
    def load_avatar_model(self, model_path: str = None) -> bool:
        """
        Load an avatar model.
        
        Args:
            model_path: Path to the avatar model file
            
        Returns:
            True if loaded successfully, False otherwise
        """
        if not self.config["avatar"]["enabled"] or not self.avatar_interaction:
            return False
        
        # Use configured model path if none specified
        model_path = model_path or self.config["avatar"]["model_path"]
        if not model_path:
            return False
        
        return self.avatar_interaction.load_avatar_model(model_path)
    
    def send_message(self, message: str, user_id: str = None) -> bool:
        """
        Send a message in the real-time interaction channel.
        
        Args:
            message: Message to send
            user_id: ID of the recipient (broadcasts to channel if None)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.config["real_time_interaction"]["enabled"] or not self.avatar_interaction:
            return False
        
        return self.avatar_interaction.send_message(message, user_id)
    
    def _log_interaction_event(self, event_type: str, data: Dict):
        """
        Log an interaction event.
        
        Args:
            event_type: Type of event
            data: Event data
        """
        if not self.config["logging"]["enabled"]:
            return
        
        # Add event type to data
        data["event_type"] = event_type
        
        # Add to interaction history
        self.interaction_history.append(data)
        
        # Save to log file if configured
        if self.config["logging"]["log_interactions"]:
            log_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'logs'
            )
            os.makedirs(log_dir, exist_ok=True)
            
            log_file = os.path.join(log_dir, f"{self.current_session_id}.jsonl")
            
            with open(log_file, 'a') as f:
                f.write(json.dumps(data) + '\n')
    
    def save_interaction_history(self, path: str = None):
        """
        Save the interaction history to a file.
        
        Args:
            path: Path to save the history (JSON format)
        """
        if not self.interaction_history:
            return
        
        if path is None:
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'interaction_history.json'
            )
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(self.interaction_history, f, indent=2)
    
    def release_resources(self):
        """Release all resources used by the interaction manager."""
        # End current session if active
        if self.is_interacting:
            self.end_interaction_session()
        
        # Release avatar interaction resources
        if self.avatar_interaction:
            self.avatar_interaction.release()
        
        # Save interaction history
        self.save_interaction_history()
    
    def __del__(self):
        """Destructor to ensure resources are released."""
        self.release_resources()
