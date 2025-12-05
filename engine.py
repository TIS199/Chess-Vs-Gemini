from google import genai
from google.genai import types
import chess
import time
import logging
from utils import log_game, log_ai

class ChessEngine:
    def __init__(self, api_key, model_name, game_logger=None, ai_logger=None):
        self.api_key = api_key
        self.model_name = model_name
        self.game_logger = game_logger
        self.ai_logger = ai_logger
        
        # Initialize Google GenAI Client
        self.client = genai.Client(api_key=self.api_key)
        
        # Rate Limiting Configuration
        self.last_request_time = 0
        self.min_delay = self._get_rate_limit(model_name)
        
    def _get_rate_limit(self, model_name):
        """Determines the rate limit based on the model name."""
        name_lower = model_name.lower()
        if "gemini-3" in name_lower or "gemini-2.5" in name_lower or "gemini-1.5-pro" in name_lower:
            return 35.0 # Approx 2 RPM
        elif "flash" in name_lower:
            return 6.0 # Approx 10 RPM
        else:
            return 6.0 # Default conservative limit for others

    def _wait_for_rate_limit(self):
        """Blocks until the rate limit window allows a new request."""
        now = time.time()
        elapsed = now - self.last_request_time
        if elapsed < self.min_delay:
            wait_time = self.min_delay - elapsed
            log_game(self.game_logger, f"Rate limit active. Waiting {wait_time:.2f} seconds.")
            time.sleep(wait_time)
        self.last_request_time = time.time()

    def get_ai_move(self, board, pgn_history):
        """Generates a move using Gemini, with retries for illegal moves."""
        
        fen = board.fen()
        color = "White" if board.turn == chess.WHITE else "Black"
        
        system_instruction = (
            f"You are a Super Grandmaster Chess Engine (Elo 3500+). You are playing {color}. "
            f"The current position is {fen}. The game history is {pgn_history}. "
            "Analyze the position deeply. You must output a LEGAL move in UCI format (e.g., e2e4, a7a8q). Show no mercy."
            "If you provide an explanation, put it after the move. Start your response with the move."
        )

        attempts = 0
        max_attempts = 3
        
        while attempts < max_attempts:
            self._wait_for_rate_limit()
            
            try:
                log_ai(self.ai_logger, f"Sending Prompt to {self.model_name}:\n{system_instruction}")
                
                # Configure generation options
                config_args = {}
                
                # Add thinking config if using Gemini 3+
                if "gemini-3" in self.model_name.lower():
                    # Use low thinking level for speed/efficiency in chess context unless specific depth requested
                    config_args['thinking_config'] = types.ThinkingConfig(thinking_level="low")
                
                generate_config = types.GenerateContentConfig(**config_args)

                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=system_instruction,
                    config=generate_config
                )
                
                # Validate response
                if not response or not hasattr(response, 'text'):
                    log_game(self.game_logger, "API returned invalid response (no text)")
                    attempts += 1
                    continue
                
                response_text = response.text.strip() if response.text else ""
                
                if not response_text:
                    log_game(self.game_logger, "API returned empty response")
                    attempts += 1
                    continue
                
                log_ai(self.ai_logger, f"Received Response:\n{response_text}")
                
                # Extract first word as the move
                words = response_text.split()
                if not words:
                    log_game(self.game_logger, "Response contains no parseable text")
                    attempts += 1
                    continue
                    
                potential_move = words[0].replace(".", "").replace(",", "").strip()
                
                # Validate Move
                move = chess.Move.from_uci(potential_move)
                if move in board.legal_moves:
                    return potential_move
                else:
                    log_game(self.game_logger, f"Illegal move received: {potential_move}")
                    error_msg = f"Move {potential_move} is illegal. Legal moves are: {[m.uci() for m in board.legal_moves]}. Try again."
                    system_instruction += f"\nPrevious attempt failed. {error_msg}"
                    attempts += 1
            
            except Exception as e:
                log_game(self.game_logger, f"API Error: {e}")
                
                # Check for 429 Resource Exhausted
                if "429" in str(e):
                    log_game(self.game_logger, "Hit 429 Rate Limit. Waiting 60 seconds...")
                    time.sleep(60)
                else:
                    attempts += 1 
                    pass 

        log_game(self.game_logger, "Failed to generate a legal move after max attempts.")
        return None


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
