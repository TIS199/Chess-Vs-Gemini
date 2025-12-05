import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logging():
    """Sets up logging for game debug and AI conversation."""
    
    # Ensure log directory exists
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Game Debug Log
    game_logger = logging.getLogger('game_debug')
    game_logger.setLevel(logging.DEBUG)
    game_handler = RotatingFileHandler(os.path.join(log_dir, 'game_debug.log'), maxBytes=1024*1024, backupCount=5)
    game_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    game_handler.setFormatter(game_formatter)
    game_logger.addHandler(game_handler)

    # AI Conversation Log
    ai_logger = logging.getLogger('ai_conversation')
    ai_logger.setLevel(logging.INFO)
    ai_handler = RotatingFileHandler(os.path.join(log_dir, 'ai_conversation.log'), maxBytes=1024*1024, backupCount=5)
    ai_formatter = logging.Formatter('%(asctime)s - %(message)s')
    ai_handler.setFormatter(ai_formatter)
    ai_logger.addHandler(ai_handler)

    return game_logger, ai_logger

def log_game(logger, message):
    if logger:
        logger.debug(message)

def log_ai(logger, message):
    if logger:
        logger.info(message)


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
