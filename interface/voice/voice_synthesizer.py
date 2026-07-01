import os
import json
import requests
import base64
from typing import Dict, List, Optional, Any
import tempfile
from datetime import datetime

class VoiceSynthesizer:
    """
    Synthesizes speech for Agent Reid using various text-to-speech services.
    Supports voice cloning and emotional expression.
    """
    
    def __init__(self, api_key: str = None, service: str = "elevenlabs", config_path: str = None):
        """
        Initialize the voice synthesizer.
        
        Args:
            api_key: API key for the TTS service
            service: TTS service to use ("elevenlabs", "azure", "google")
            config_path: Path to the voice configuration file (JSON format)
        """
        self.api_key = api_key or os.environ.get(f"{service.upper()}_API_KEY")
        self.service = service
        
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'config',
                'voice.json'
            )
        
        self.config_path = config_path
        self.voice_config = self._load_config()
        
        # Set up service-specific endpoints
        self.endpoints = {
            "elevenlabs": {
                "base_url": "https://api.elevenlabs.io/v1",
                "tts_endpoint": "/text-to-speech/{voice_id}",
                "voices_endpoint": "/voices"
            },
            "azure": {
                "base_url": "https://{region}.tts.speech.microsoft.com/cognitiveservices",
                "tts_endpoint": "/v1",
                "voices_endpoint": "/v1/voices"
            },
            "google": {
                "base_url": "https://texttospeech.googleapis.com",
                "tts_endpoint": "/v1/text:synthesize",
                "voices_endpoint": "/v1/voices"
            }
        }
    
    def _load_config(self) -> Dict:
        """Load voice configuration from JSON file."""
        default_config = {
            "voice_id": None,
            "voice_name": "Agent Reid",
            "language": "en-US",
            "gender": "neutral",
            "speaking_rate": 1.0,
            "pitch": 0.0,
            "volume": 1.0,
            "emotion_settings": {
                "neutral": {"speaking_rate": 1.0, "pitch": 0.0},
                "happy": {"speaking_rate": 1.1, "pitch": 1.0},
                "sad": {"speaking_rate": 0.9, "pitch": -1.0},
                "excited": {"speaking_rate": 1.2, "pitch": 2.0},
                "calm": {"speaking_rate": 0.8, "pitch": -0.5}
            },
            "service_specific": {
                "elevenlabs": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "style": 0.0,
                    "use_speaker_boost": True
                },
                "azure": {
                    "voice_name": "en-US-AriaNeural",
                    "style": "neutral",
                    "role": "Assistant"
                },
                "google": {
                    "voice_name": "en-US-Neural2-F",
                    "audio_encoding": "MP3",
                    "audio_profile": "wearable-class-device"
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
            print(f"Error loading voice configuration: {e}")
            return default_config
    
    def synthesize_speech(self, text: str, output_path: str = None, emotion: str = "neutral") -> str:
        """
        Synthesize speech from text.
        
        Args:
            text: Text to synthesize
            output_path: Path to save the audio file (generates a temp file if None)
            emotion: Emotion to express in the speech
            
        Returns:
            Path to the generated audio file
        """
        if not self.api_key:
            raise ValueError(f"{self.service} API key is required")
        
        # Apply emotion settings
        voice_params = self._get_emotion_voice_params(emotion)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            output_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'voice'
            )
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"speech_{timestamp}.mp3")
        
        # Call the appropriate service
        if self.service == "elevenlabs":
            return self._synthesize_elevenlabs(text, output_path, voice_params)
        elif self.service == "azure":
            return self._synthesize_azure(text, output_path, voice_params)
        elif self.service == "google":
            return self._synthesize_google(text, output_path, voice_params)
        else:
            raise ValueError(f"Unsupported TTS service: {self.service}")
    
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
            "speaking_rate": self.voice_config.get("speaking_rate", 1.0),
            "pitch": self.voice_config.get("pitch", 0.0),
            "volume": self.voice_config.get("volume", 1.0)
        }
        
        # Apply emotion-specific adjustments if available
        emotion_settings = self.voice_config.get("emotion_settings", {})
        if emotion in emotion_settings:
            for key, value in emotion_settings[emotion].items():
                params[key] = value
        
        return params
    
    def _synthesize_elevenlabs(self, text: str, output_path: str, voice_params: Dict) -> str:
        """
        Synthesize speech using ElevenLabs API.
        
        Args:
            text: Text to synthesize
            output_path: Path to save the audio file
            voice_params: Voice parameters
            
        Returns:
            Path to the generated audio file
        """
        # Get voice ID
        voice_id = self.voice_config.get("voice_id")
        if not voice_id:
            # Use a default voice if none is specified
            voice_id = "21m00Tcm4TlvDq8ikWAM"  # Default ElevenLabs voice
        
        # Get service-specific parameters
        service_params = self.voice_config.get("service_specific", {}).get("elevenlabs", {})
        
        # Prepare request
        url = f"{self.endpoints['elevenlabs']['base_url']}{self.endpoints['elevenlabs']['tts_endpoint'].format(voice_id=voice_id)}"
        
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": service_params.get("stability", 0.5),
                "similarity_boost": service_params.get("similarity_boost", 0.75),
                "style": service_params.get("style", 0.0),
                "use_speaker_boost": service_params.get("use_speaker_boost", True)
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            # Save audio to file
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            return output_path
        except Exception as e:
            print(f"Error synthesizing speech with ElevenLabs: {e}")
            return None
    
    def _synthesize_azure(self, text: str, output_path: str, voice_params: Dict) -> str:
        """
        Synthesize speech using Azure Text-to-Speech API.
        
        Args:
            text: Text to synthesize
            output_path: Path to save the audio file
            voice_params: Voice parameters
            
        Returns:
            Path to the generated audio file
        """
        # Get service-specific parameters
        service_params = self.voice_config.get("service_specific", {}).get("azure", {})
        region = os.environ.get("AZURE_REGION", "eastus")
        
        # Prepare request
        url = f"{self.endpoints['azure']['base_url'].format(region=region)}{self.endpoints['azure']['tts_endpoint']}"
        
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-16khz-128kbitrate-mono-mp3"
        }
        
        # Create SSML
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="{self.voice_config.get('language', 'en-US')}">
            <voice name="{service_params.get('voice_name', 'en-US-AriaNeural')}">
                <mstts:express-as style="{service_params.get('style', 'neutral')}" role="{service_params.get('role', 'Assistant')}">
                    <prosody rate="{voice_params.get('speaking_rate')}" pitch="{voice_params.get('pitch')}Hz" volume="{voice_params.get('volume')}">
                        {text}
                    </prosody>
                </mstts:express-as>
            </voice>
        </speak>
        """
        
        try:
            response = requests.post(url, headers=headers, data=ssml.encode('utf-8'))
            response.raise_for_status()
            
            # Save audio to file
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            return output_path
        except Exception as e:
            print(f"Error synthesizing speech with Azure: {e}")
            return None
    
    def _synthesize_google(self, text: str, output_path: str, voice_params: Dict) -> str:
        """
        Synthesize speech using Google Text-to-Speech API.
        
        Args:
            text: Text to synthesize
            output_path: Path to save the audio file
            voice_params: Voice parameters
            
        Returns:
            Path to the generated audio file
        """
        # Get service-specific parameters
        service_params = self.voice_config.get("service_specific", {}).get("google", {})
        
        # Prepare request
        url = f"{self.endpoints['google']['base_url']}{self.endpoints['google']['tts_endpoint']}"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "input": {"text": text},
            "voice": {
                "languageCode": self.voice_config.get("language", "en-US"),
                "name": service_params.get("voice_name", "en-US-Neural2-F"),
                "ssmlGender": self.voice_config.get("gender", "NEUTRAL").upper()
            },
            "audioConfig": {
                "audioEncoding": service_params.get("audio_encoding", "MP3"),
                "speakingRate": voice_params.get("speaking_rate"),
                "pitch": voice_params.get("pitch"),
                "volumeGainDb": voice_params.get("volume"),
                "effectsProfileId": [service_params.get("audio_profile", "wearable-class-device")]
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            # Decode audio content
            audio_content = response.json().get("audioContent")
            if not audio_content:
                raise ValueError("No audio content in response")
            
            audio_data = base64.b64decode(audio_content)
            
            # Save audio to file
            with open(output_path, 'wb') as f:
                f.write(audio_data)
            
            return output_path
        except Exception as e:
            print(f"Error synthesizing speech with Google: {e}")
            return None
    
    def list_available_voices(self) -> List[Dict]:
        """
        List available voices from the TTS service.
        
        Returns:
            List of available voices
        """
        if not self.api_key:
            raise ValueError(f"{self.service} API key is required")
        
        # Call the appropriate service
        if self.service == "elevenlabs":
            return self._list_elevenlabs_voices()
        elif self.service == "azure":
            return self._list_azure_voices()
        elif self.service == "google":
            return self._list_google_voices()
        else:
            raise ValueError(f"Unsupported TTS service: {self.service}")
    
    def _list_elevenlabs_voices(self) -> List[Dict]:
        """
        List available voices from ElevenLabs.
        
        Returns:
            List of available voices
        """
        url = f"{self.endpoints['elevenlabs']['base_url']}{self.endpoints['elevenlabs']['voices_endpoint']}"
        
        headers = {
            "xi-api-key": self.api_key
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            return response.json().get("voices", [])
        except Exception as e:
            print(f"Error listing ElevenLabs voices: {e}")
            return []
    
    def _list_azure_voices(self) -> List[Dict]:
        """
        List available voices from Azure.
        
        Returns:
            List of available voices
        """
        region = os.environ.get("AZURE_REGION", "eastus")
        url = f"{self.endpoints['azure']['base_url'].format(region=region)}{self.endpoints['azure']['voices_endpoint']}"
        
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error listing Azure voices: {e}")
            return []
    
    def _list_google_voices(self) -> List[Dict]:
        """
        List available voices from Google.
        
        Returns:
            List of available voices
        """
        url = f"{self.endpoints['google']['base_url']}{self.endpoints['google']['voices_endpoint']}"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
        
        params = {
            "languageCode": self.voice_config.get("language", "en-US")
        }
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            return response.json().get("voices", [])
        except Exception as e:
            print(f"Error listing Google voices: {e}")
            return []
    
    def create_voice_clone(self, name: str, description: str, samples: List[str]) -> Dict:
        """
        Create a voice clone using audio samples.
        
        Args:
            name: Name for the voice
            description: Description of the voice
            samples: List of paths to audio samples
            
        Returns:
            Dictionary with voice clone details
        """
        if self.service != "elevenlabs":
            raise ValueError("Voice cloning is currently only supported with ElevenLabs")
        
        if not self.api_key:
            raise ValueError("ElevenLabs API key is required")
        
        url = f"{self.endpoints['elevenlabs']['base_url']}{self.endpoints['elevenlabs']['voices_endpoint']}"
        
        headers = {
            "xi-api-key": self.api_key
        }
        
        # Prepare files
        files = []
        for i, sample_path in enumerate(samples):
            if not os.path.exists(sample_path):
                print(f"Warning: Sample file not found: {sample_path}")
                continue
                
            files.append(
                ('files', (f"sample_{i}.mp3", open(sample_path, 'rb'), 'audio/mpeg'))
            )
        
        if not files:
            raise ValueError("No valid audio samples provided")
        
        # Prepare form data
        data = {
            "name": name,
            "description": description
        }
        
        try:
            response = requests.post(url, headers=headers, data=data, files=files)
            response.raise_for_status()
            
            result = response.json()
            
            # Update voice config with new voice ID
            self.voice_config["voice_id"] = result.get("voice_id")
            self.voice_config["voice_name"] = name
            self._save_config()
            
            return result
        except Exception as e:
            print(f"Error creating voice clone: {e}")
            return {"error": str(e)}
    
    def _save_config(self):
        """Save the current voice configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.voice_config, f, indent=2)
        except Exception as e:
            print(f"Error saving voice configuration: {e}")
    
    def get_voice_info(self, voice_id: str = None) -> Dict:
        """
        Get information about a specific voice.
        
        Args:
            voice_id: ID of the voice (uses stored ID if None)
            
        Returns:
            Dictionary with voice details
        """
        if not self.api_key:
            raise ValueError(f"{self.service} API key is required")
        
        voice_id = voice_id or self.voice_config.get("voice_id")
        if not voice_id:
            raise ValueError("No voice ID provided or stored")
        
        # Call the appropriate service
        if self.service == "elevenlabs":
            url = f"{self.endpoints['elevenlabs']['base_url']}{self.endpoints['elevenlabs']['voices_endpoint']}/{voice_id}"
            
            headers = {
                "xi-api-key": self.api_key
            }
            
            try:
                response = requests.get(url, headers=headers)
                response.raise_for_status()
                
                return response.json()
            except Exception as e:
                print(f"Error getting voice info: {e}")
                return {"error": str(e)}
        else:
            raise ValueError(f"Getting voice info is currently only supported with ElevenLabs")
    
    def delete_voice(self, voice_id: str = None) -> bool:
        """
        Delete a voice.
        
        Args:
            voice_id: ID of the voice to delete (uses stored ID if None)
            
        Returns:
            True if deleted successfully, False otherwise
        """
        if not self.api_key:
            raise ValueError(f"{self.service} API key is required")
        
        voice_id = voice_id or self.voice_config.get("voice_id")
        if not voice_id:
            raise ValueError("No voice ID provided or stored")
        
        # Call the appropriate service
        if self.service == "elevenlabs":
            url = f"{self.endpoints['elevenlabs']['base_url']}{self.endpoints['elevenlabs']['voices_endpoint']}/{voice_id}"
            
            headers = {
                "xi-api-key": self.api_key
            }
            
            try:
                response = requests.delete(url, headers=headers)
                response.raise_for_status()
                
                # Update voice config
                if voice_id == self.voice_config.get("voice_id"):
                    self.voice_config["voice_id"] = None
                    self._save_config()
                
                return True
            except Exception as e:
                print(f"Error deleting voice: {e}")
                return False
        else:
            raise ValueError(f"Deleting voices is currently only supported with ElevenLabs")
