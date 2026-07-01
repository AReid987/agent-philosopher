#!/usr/bin/env python3

import os
import sys
import argparse
import logging
from datetime import datetime

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from interface.voice.voice_factory import VoiceFactory
from interface.voice.chatterbox_synthesizer import ChatterboxSynthesizer

def setup_logging(log_level=logging.INFO):
    """Set up logging configuration."""
    log_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        'data',
        'logs'
    )
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"voice_training_{datetime.now().strftime('%Y%m%d%H%M%S')}.log")
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Train voice models for Agent Reid")
    
    # Training options
    parser.add_argument("--audio-dir", type=str, required=True, help="Directory containing audio samples")
    parser.add_argument("--output-model", type=str, help="Path to save the trained model")
    parser.add_argument("--engine", type=str, default="chatterbox", choices=["chatterbox"], help="Voice engine to train")
    
    # Configuration
    parser.add_argument("--config", type=str, help="Path to configuration file")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    return parser.parse_args()

def train_chatterbox_voice(audio_dir, output_model_path=None):
    """Train a Chatterbox voice model."""
    logging.info(f"Training Chatterbox voice model with audio from: {audio_dir}")
    
    # Create Chatterbox synthesizer
    synthesizer = ChatterboxSynthesizer()
    
    # Train voice model
    model_path = synthesizer.train_voice(audio_dir, output_model_path)
    
    if model_path:
        logging.info(f"Voice model trained successfully: {model_path}")
        return model_path
    else:
        logging.error("Voice model training failed")
        return None

def main():
    """Main function."""
    args = parse_args()
    
    # Set up logging
    setup_logging(logging.DEBUG if args.verbose else logging.INFO)
    
    # Check if audio directory exists
    if not os.path.isdir(args.audio_dir):
        logging.error(f"Audio directory not found: {args.audio_dir}")
        sys.exit(1)
    
    # Train voice model based on engine
    if args.engine == "chatterbox":
        model_path = train_chatterbox_voice(args.audio_dir, args.output_model)
        
        if model_path:
            print(f"Voice model trained successfully: {model_path}")
            
            # Update voice factory configuration
            voice_factory = VoiceFactory(args.config)
            voice_factory.config["engines"]["chatterbox"]["model_path"] = model_path
            voice_factory.config["engines"]["chatterbox"]["enabled"] = True
            voice_factory._save_config()
            
            print("Voice factory configuration updated")
        else:
            print("Voice model training failed")
            sys.exit(1)
    else:
        logging.error(f"Unsupported voice engine for training: {args.engine}")
        sys.exit(1)

if __name__ == "__main__":
    main()
