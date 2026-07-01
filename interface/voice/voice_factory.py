import os
import json
import logging
from typing import Dict, Optional

from interface.voice.voice_synthesizer import VoiceSynthesizer
from interface.voice.chatterbox_synthesizer import ChatterboxSynthesizer

class VoiceFactory:
    """
    Factory class for creating voice synthesizers based on configuration.
    Supports multiple voice synthesis engines.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the voice factory.
        
        Args:
            config_path: Path to the voice configuration file (JSON format)
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'voice.json'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
        
        # Set up logging
        self.logger = logging.getLogger("VoiceFactory")
    
    def _load_config(self) -> Dict:
        """Load voice configuration from JSON file."""
        default_config = {
            "default_engine": "elevenlabs",
            "engines": {
                "elevenlabs": {
                    "enabled": True,
                    "api_key": None,
                    "voice_id": None
                },
                "azure": {
                    "enabled": False,
                    "api_key": None,
                    "region": "eastus"
                },
                "google": {
                    "enabled": False,
                    "api_key": None
                },
                "chatterbox": {
                    "enabled": True,
                    "model_path": None
                }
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
            self.logger.error(f"Error loading voice configuration: {e}")
            return default_config
    
    def create_synthesizer(self, engine: str = None) -> Optional[object]:
        """
        Create a voice synthesizer for the specified engine.
        
        Args:
            engine: Voice synthesis engine to use (elevenlabs, azure, google, chatterbox)
            
        Returns:
            Voice synthesizer instance
        """
        # Use default engine if none specified
        if engine is None:
            engine = self.config.get("default_engine", "elevenlabs")
        
        # Check if engine is enabled
        engine_config = self.config.get("engines", {}).get(engine, {})
        if not engine_config.get("enabled", False):
            self.logger.warning(f"Voice engine '{engine}' is not enabled")
            return None
        
        # Create synthesizer based on engine
        try:
            if engine == "chatterbox":
                return ChatterboxSynthesizer()
            else:
                # For other engines, use the standard VoiceSynthesizer with the appropriate service
                api_key = engine_config.get("api_key") or os.environ.get(f"{engine.upper()}_API_KEY")
                return VoiceSynthesizer(api_key=api_key, service=engine)
        except Exception as e:
            self.logger.error(f"Error creating voice synthesizer for engine '{engine}': {e}")
            return None
    
    def get_available_engines(self) -> Dict[str, bool]:
        """
        Get a dictionary of available voice engines and their enabled status.
        
        Returns:
            Dictionary mapping engine names to enabled status
        """
        engines = {}
        for engine, config in self.config.get("engines", {}).items():
            engines[engine] = config.get("enabled", False)
        return engines
    
    def set_default_engine(self, engine: str) -> bool:
        """
        Set the default voice engine.
        
        Args:
            engine: Voice engine to set as default
            
        Returns:
            True if successful, False otherwise
        """
        if engine not in self.config.get("engines", {}):
            self.logger.error(f"Unknown voice engine: {engine}")
            return False
        
        if not self.config.get("engines", {}).get(engine, {}).get("enabled", False):
            self.logger.error(f"Voice engine '{engine}' is not enabled")
            return False
        
        self.config["default_engine"] = engine
        self._save_config()
        return True
    
    def enable_engine(self, engine: str, enabled: bool = True) -> bool:
        """
        Enable or disable a voice engine.
        
        Args:
            engine: Voice engine to enable/disable
            enabled: Whether to enable or disable the engine
            
        Returns:
            True if successful, False otherwise
        """
        if engine not in self.config.get("engines", {}):
            self.logger.error(f"Unknown voice engine: {engine}")
            return False
        
        self.config["engines"][engine]["enabled"] = enabled
        self._save_config()
        return True
    
    def _save_config(self):
        """Save the current configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving voice configuration: {e}")
    
    def train_chatterbox_voice(self, audio_dir: str, output_model_path: str = None) -> str:
        """
        Train a custom Chatterbox voice model using audio samples.
        
        Args:
            audio_dir: Directory containing audio samples
            output_model_path: Path to save the trained model
            
        Returns:
            Path to the trained model
        """
        try:
            # Create Chatterbox synthesizer
            synthesizer = ChatterboxSynthesizer()
            
            # Train voice model
            model_path = synthesizer.train_voice(audio_dir, output_model_path)
            
            if model_path:
                # Update config with new model path
                self.config["engines"]["chatterbox"]["model_path"] = model_path
                self._save_config()
            
            return model_path
        except Exception as e:
            self.logger.error(f"Error training Chatterbox voice: {e}")
            return None
