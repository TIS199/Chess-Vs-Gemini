import json
import sys
import os
from engine import ChessEngine
from uci_server import UCIServer
from utils import setup_logging

def load_config():
    config_path = "config.json"
    if not os.path.exists(config_path):
        print("Error: config.json not found.")
        sys.exit(1)
    
    with open(config_path, 'r') as f:
        return json.load(f)

def main():
    config = load_config()
    game_logger, ai_logger = setup_logging()
    
    api_key = config.get("api_key")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("Error: Please set a valid 'api_key' in config.json")
        sys.exit(1)
        
    engine = ChessEngine(
        api_key=api_key,
        model_name=config.get("model_name", "gemini-3-pro"),
        game_logger=game_logger,
        ai_logger=ai_logger
    )
    
    server = UCIServer(
        host=config.get("host", "0.0.0.0"),
        port=config.get("port", 8080),
        engine=engine,
        game_logger=game_logger
    )
    
    server.start()

if __name__ == "__main__":
    main()


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
