import os
import json
import requests
from typing import Dict, List, Optional, Any
import base64
from datetime import datetime

class ReadyPlayerMeAvatarGenerator:
    """
    Generates and manages 3D avatars using the Ready Player Me API.
    """
    
    def __init__(self, api_key: str = None, config_path: str = None):
        """
        Initialize the Ready Player Me avatar generator.
        
        Args:
            api_key: Ready Player Me API key
            config_path: Path to the avatar configuration file (JSON format)
        """
        self.api_key = api_key or os.environ.get("READY_PLAYER_ME_API_KEY")
        
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
                'config',
                'avatar.json'
            )
        
        self.config_path = config_path
        self.avatar_config = self._load_config()
        self.base_url = "https://api.readyplayer.me/v1"
    
    def _load_config(self) -> Dict:
        """Load avatar configuration from JSON file."""
        default_config = {
            "avatar_id": None,
            "style": "realistic",
            "gender": "neutral",
            "face_features": {
                "eye_color": "brown",
                "skin_color": "medium",
                "hair_color": "black",
                "hair_style": "short"
            },
            "outfit": {
                "top": "casual_shirt",
                "bottom": "jeans",
                "shoes": "sneakers",
                "accessories": []
            },
            "expressions": {
                "neutral": "default.glb",
                "happy": "happy.glb",
                "sad": "sad.glb",
                "surprised": "surprised.glb",
                "thoughtful": "thoughtful.glb"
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
            print(f"Error loading avatar configuration: {e}")
            return default_config
    
    def create_avatar_from_image(self, image_path: str) -> Dict:
        """
        Create an avatar from a reference image using Ready Player Me API.
        
        Args:
            image_path: Path to the reference image
            
        Returns:
            Dictionary with avatar details
        """
        if not self.api_key:
            raise ValueError("Ready Player Me API key is required")
        
        # Read and encode image
        with open(image_path, 'rb') as f:
            image_data = f.read()
            encoded_image = base64.b64encode(image_data).decode('utf-8')
        
        # API endpoint for avatar creation
        url = f"{self.base_url}/avatars"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "image": encoded_image,
            "style": self.avatar_config.get("style", "realistic"),
            "gender": self.avatar_config.get("gender", "neutral")
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            # Update avatar config with new ID
            self.avatar_config["avatar_id"] = result.get("id")
            self._save_config()
            
            return result
        except requests.exceptions.RequestException as e:
            print(f"Error creating avatar: {e}")
            return {"error": str(e)}
    
    def customize_avatar(self, avatar_id: str = None, customization: Dict = None) -> Dict:
        """
        Customize an existing avatar.
        
        Args:
            avatar_id: ID of the avatar to customize (uses stored ID if None)
            customization: Customization parameters
            
        Returns:
            Dictionary with updated avatar details
        """
        if not self.api_key:
            raise ValueError("Ready Player Me API key is required")
        
        avatar_id = avatar_id or self.avatar_config.get("avatar_id")
        if not avatar_id:
            raise ValueError("No avatar ID provided or stored")
        
        # API endpoint for avatar customization
        url = f"{self.base_url}/avatars/{avatar_id}/customize"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Use provided customization or default from config
        payload = customization or {
            "face_features": self.avatar_config.get("face_features", {}),
            "outfit": self.avatar_config.get("outfit", {})
        }
        
        try:
            response = requests.put(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            # Update avatar config with customization
            if customization:
                if "face_features" in customization:
                    self.avatar_config["face_features"] = customization["face_features"]
                if "outfit" in customization:
                    self.avatar_config["outfit"] = customization["outfit"]
                self._save_config()
            
            return result
        except requests.exceptions.RequestException as e:
            print(f"Error customizing avatar: {e}")
            return {"error": str(e)}
    
    def get_avatar_model(self, avatar_id: str = None, format: str = "glb") -> Dict:
        """
        Get the 3D model for an avatar.
        
        Args:
            avatar_id: ID of the avatar (uses stored ID if None)
            format: Format of the 3D model (glb, gltf, etc.)
            
        Returns:
            Dictionary with model URL
        """
        if not self.api_key:
            raise ValueError("Ready Player Me API key is required")
        
        avatar_id = avatar_id or self.avatar_config.get("avatar_id")
        if not avatar_id:
            raise ValueError("No avatar ID provided or stored")
        
        # API endpoint for avatar model
        url = f"{self.base_url}/avatars/{avatar_id}/models"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
        
        params = {
            "format": format
        }
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            result = response.json()
            
            # Store the model URL in the avatar config
            self.avatar_config["model_url"] = result.get("url")
            self._save_config()
            
            return result
        except requests.exceptions.RequestException as e:
            print(f"Error getting avatar model: {e}")
            return {"error": str(e)}
    
    def get_avatar_expression(self, expression: str = "neutral") -> str:
        """
        Get the URL for an avatar with a specific expression.
        
        Args:
            expression: Name of the expression (neutral, happy, sad, etc.)
            
        Returns:
            URL to the avatar model with the specified expression
        """
        expressions = self.avatar_config.get("expressions", {})
        
        if expression in expressions:
            avatar_id = self.avatar_config.get("avatar_id")
            if not avatar_id:
                return None
            
            # Construct URL for the expression model
            # This is a simplified approach; in reality, you might need to call the API
            return f"{self.base_url}/avatars/{avatar_id}/expressions/{expressions[expression]}"
        
        return None
    
    def _save_config(self):
        """Save the current avatar configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.avatar_config, f, indent=2)
        except Exception as e:
            print(f"Error saving avatar configuration: {e}")
    
    def download_avatar_model(self, output_path: str = None, avatar_id: str = None, format: str = "glb") -> str:
        """
        Download the avatar model to a local file.
        
        Args:
            output_path: Path to save the model file
            avatar_id: ID of the avatar (uses stored ID if None)
            format: Format of the 3D model (glb, gltf, etc.)
            
        Returns:
            Path to the downloaded file
        """
        # Get the model URL
        model_info = self.get_avatar_model(avatar_id, format)
        
        if "error" in model_info:
            return None
        
        model_url = model_info.get("url")
        if not model_url:
            return None
        
        # Determine output path
        if output_path is None:
            avatar_id = avatar_id or self.avatar_config.get("avatar_id")
            output_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
                'data',
                'avatars'
            )
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"{avatar_id}.{format}")
        
        # Download the model
        try:
            response = requests.get(model_url)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            return output_path
        except Exception as e:
            print(f"Error downloading avatar model: {e}")
            return None
