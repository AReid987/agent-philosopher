#!/usr/bin/env python3

import os
import sys
import argparse
import logging
from datetime import datetime

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from python.agent_engine.agent_reid import AgentReid

def setup_logging(log_level=logging.INFO):
    """Set up logging configuration."""
    log_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        'data',
        'logs'
    )
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"agent_reid_{datetime.now().strftime('%Y%m%d%H%M%S')}.log")
    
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
    parser = argparse.ArgumentParser(description="Run Agent Reid")
    
    # Mode selection
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--interactive", action="store_true", help="Run in interactive mode")
    mode_group.add_argument("--daily-routine", action="store_true", help="Run daily routine")
    mode_group.add_argument("--server", action="store_true", help="Run as a server")
    
    # Configuration
    parser.add_argument("--config", type=str, help="Path to configuration file")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    # Server options
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Server host (for server mode)")
    parser.add_argument("--port", type=int, default=8000, help="Server port (for server mode)")
    
    return parser.parse_args()

def run_server(host, port, config_path=None):
    """Run Agent Reid as a server."""
    try:
        import uvicorn
        from fastapi import FastAPI
        
        # Import server module
        from python.agent_engine.server import create_app
        
        # Create FastAPI app
        app = create_app(config_path)
        
        # Run server
        uvicorn.run(app, host=host, port=port)
    except ImportError:
        logging.error("FastAPI and uvicorn are required for server mode. Install with: pip install fastapi uvicorn")
        sys.exit(1)

def main():
    """Main function."""
    args = parse_args()
    
    # Set up logging
    setup_logging(logging.DEBUG if args.verbose else logging.INFO)
    
    if args.server:
        # Run as server
        run_server(args.host, args.port, args.config)
    else:
        # Initialize agent
        agent = AgentReid(config_path=args.config)
        
        if args.interactive:
            # Run in interactive mode
            agent.run_interactive_session()
        elif args.daily_routine:
            # Run daily routine
            agent.start()
            agent.run_daily_routine()
            agent.stop()

if __name__ == "__main__":
    main()
