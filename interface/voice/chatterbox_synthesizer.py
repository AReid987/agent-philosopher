import os
import json
import subprocess
import tempfile
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

class ChatterboxSynthesizer:
    """
    Synthesizes speech for Agent Reid using Resemble AI's Chatterbox TTS.
    Provides high-quality voice synthesis with emotion control.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the Chatterbox synthesizer.
        
        Args:
            config_path: Path to the Chatterbox configuration file (JSON format)
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'chatterbox.json'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
        
        # Set up logging
        self.logger = logging.getLogger("ChatterboxSynthesizer")
        
        # Check if Chatterbox is installed
        self._check_installation()
    
    def _load_config(self) -> Dict:
        """Load Chatterbox configuration from JSON file."""
        default_config = {
            "model_path": None,
            "voice_name": "agent_reid",
            "language": "en",
            "speaking_rate": 1.0,
            "pitch": 0.0,
            "energy": 1.0,
            "emotion_settings": {
                "neutral": {"speaking_rate": 1.0, "pitch": 0.0, "energy": 1.0},
                "happy": {"speaking_rate": 1.1, "pitch": 0.5, "energy": 1.2},
                "sad": {"speaking_rate": 0.9, "pitch": -0.5, "energy": 0.8},
                "excited": {"speaking_rate": 1.2, "pitch": 1.0, "energy": 1.5},
                "calm": {"speaking_rate": 0.8, "pitch": -0.2, "energy": 0.9}
            },
            "output_directory": os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'voice',
                'chatterbox'
            )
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
            self.logger.error(f"Error loading Chatterbox configuration: {e}")
            return default_config
    
    def _check_installation(self):
        """Check if Chatterbox is installed and available."""
        try:
            # Try to run Chatterbox CLI to check if it's installed
            result = subprocess.run(
                ["chatterbox", "--version"],
                capture_output=True,
                text=True,
                check=False
            )
            
            if result.returncode != 0:
                self.logger.warning("Chatterbox is not installed or not in PATH")
                self.logger.info("Install Chatterbox with: pip install chatterbox-tts")
                self.is_available = False
            else:
                self.logger.info(f"Chatterbox version: {result.stdout.strip()}")
                self.is_available = True
        except Exception as e:
            self.logger.warning(f"Error checking Chatterbox installation: {e}")
            self.logger.info("Install Chatterbox with: pip install chatterbox-tts")
            self.is_available = False
    
    def synthesize_speech(self, text: str, output_path: str = None, emotion: str = "neutral") -> str:
        """
        Synthesize speech from text using Chatterbox.
        
        Args:
            text: Text to synthesize
            output_path: Path to save the audio file (generates a temp file if None)
            emotion: Emotion to express in the speech
            
        Returns:
            Path to the generated audio file
        """
        if not self.is_available:
            self.logger.error("Chatterbox is not available")
            return None
        
        # Apply emotion settings
        voice_params = self._get_emotion_voice_params(emotion)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            output_dir = self.config.get("output_directory")
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"speech_{timestamp}.wav")
        
        # Create a temporary file for the text
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write(text)
            text_path = temp_file.name
        
        try:
            # Build Chatterbox command
            cmd = [
                "chatterbox",
                "synthesize",
                "--text-path", text_path,
                "--output-path", output_path,
                "--language", self.config.get("language", "en"),
                "--speaking-rate", str(voice_params.get("speaking_rate", 1.0)),
                "--pitch", str(voice_params.get("pitch", 0.0)),
                "--energy", str(voice_params.get("energy", 1.0))
            ]
            
            # Add model path if specified
            model_path = self.config.get("model_path")
            if model_path:
                cmd.extend(["--model-path", model_path])
            
            # Run Chatterbox
            self.logger.info(f"Running Chatterbox: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            
            if result.returncode != 0:
                self.logger.error(f"Chatterbox synthesis failed: {result.stderr}")
                return None
            
            self.logger.info(f"Chatterbox synthesis successful: {output_path}")
            return output_path
        except Exception as e:
            self.logger.error(f"Error synthesizing speech with Chatterbox: {e}")
            return None
        finally:
            # Clean up temporary file
            try:
                os.unlink(text_path)
            except:
                pass
    
    def _get_emotion_voice_params(self, emotion: str) -> Dict:
        """
        Get voice parameters adjusted for the specified emotion.
        
        Args:
            emotion: Emotion to express
            
        Returns:
            Dictionary of voice parameters
        """
        # Start with base parameters
        params = {
            "speaking_rate": self.config.get("speaking_rate", 1.0),
            "pitch": self.config.get("pitch", 0.0),
            "energy": self.config.get("energy", 1.0)
        }
        
        # Apply emotion-specific adjustments if available
        emotion_settings = self.config.get("emotion_settings", {})
        if emotion in emotion_settings:
            for key, value in emotion_settings[emotion].items():
                params[key] = value
        
        return params
    
    def train_voice(self, audio_dir: str, output_model_path: str = None) -> str:
        """
        Train a custom voice model using audio samples.
        
        Args:
            audio_dir: Directory containing audio samples
            output_model_path: Path to save the trained model
            
        Returns:
            Path to the trained model
        """
        if not self.is_available:
            self.logger.error("Chatterbox is not available")
            return None
        
        if not os.path.isdir(audio_dir):
            self.logger.error(f"Audio directory not found: {audio_dir}")
            return None
        
        # Generate output path if not provided
        if output_model_path is None:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            output_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'models',
                'chatterbox'
            )
            os.makedirs(output_dir, exist_ok=True)
            output_model_path = os.path.join(output_dir, f"voice_model_{timestamp}")
        
        try:
            # Build Chatterbox command for training
            cmd = [
                "chatterbox",
                "train",
                "--audio-dir", audio_dir,
                "--output-path", output_model_path,
                "--language", self.config.get("language", "en")
            ]
            
            # Run Chatterbox training
            self.logger.info(f"Running Chatterbox training: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            
            if result.returncode != 0:
                self.logger.error(f"Chatterbox training failed: {result.stderr}")
                return None
            
            # Update config with new model path
            self.config["model_path"] = output_model_path
            self._save_config()
            
            self.logger.info(f"Chatterbox training successful: {output_model_path}")
            return output_model_path
        except Exception as e:
            self.logger.error(f"Error training voice with Chatterbox: {e}")
            return None
    
    def _save_config(self):
        """Save the current configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving Chatterbox configuration: {e}")
    
    def convert_audio_format(self, input_path: str, output_format: str = "mp3") -> str:
        """
        Convert audio to a different format using FFmpeg.
        
        Args:
            input_path: Path to the input audio file
            output_format: Output format (mp3, wav, etc.)
            
        Returns:
            Path to the converted audio file
        """
        if not os.path.exists(input_path):
            self.logger.error(f"Input audio file not found: {input_path}")
            return None
        
        # Generate output path
        output_path = os.path.splitext(input_path)[0] + f".{output_format}"
        
        try:
            # Check if FFmpeg is available
            subprocess.run(["ffmpeg", "-version"], capture_output=True, check=False)
            
            # Run FFmpeg
            cmd = [
                "ffmpeg",
                "-i", input_path,
                "-y",  # Overwrite output file if it exists
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            
            if result.returncode != 0:
                self.logger.error(f"FFmpeg conversion failed: {result.stderr}")
                return None
            
            self.logger.info(f"Audio conversion successful: {output_path}")
            return output_path
        except Exception as e:
            self.logger.error(f"Error converting audio format: {e}")
            return None
