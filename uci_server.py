import socket
import threading
import chess

import sys
from engine import ChessEngine
from utils import log_game

class UCIServer:
    def __init__(self, host, port, engine: ChessEngine, game_logger=None):
        self.host = host
        self.port = port
        self.engine = engine
        self.game_logger = game_logger
        self.board = chess.Board()
        self.server_socket = None
        self.running = False

    def start(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            self.running = True
            log_game(self.game_logger, f"Server listening on {self.host}:{self.port}")
            print(f"Gemini UCI Proxy listening on {self.host}:{self.port}")
            
            while self.running:
                try:
                    client_socket, addr = self.server_socket.accept()
                    log_game(self.game_logger, f"Connection from {addr}")
                    client_handler = threading.Thread(target=self.handle_client, args=(client_socket,))
                    client_handler.start()
                except OSError:
                    break
        except Exception as e:
            log_game(self.game_logger, f"Server Error: {e}")
            print(f"Error starting server: {e}")

    def handle_client(self, client_socket):
        with client_socket:
            buffer = ""
            while True:
                try:
                    data = client_socket.recv(1024).decode('utf-8')
                    if not data:
                        break
                    
                    buffer += data
                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        line = line.strip()
                        if not line:
                            continue
                        
                        log_game(self.game_logger, f"UCI Command: {line}")
                        response = self.process_command(line)
                        if response:
                            log_game(self.game_logger, f"UCI Response: {response}")
                            client_socket.sendall((response + '\n').encode('utf-8'))
                        
                        if line == 'quit':
                            return
                except Exception as e:
                    log_game(self.game_logger, f"Client Handler Error: {e}")
                    break

    def process_command(self, command):
        tokens = command.split()
        if not tokens:
            return None
        
        cmd = tokens[0]
        
        if cmd == 'uci':
            return f"id name Gemini-{self.engine.model_name}-Engine\nid author GoogleAntigravity\nuciok"
        
        elif cmd == 'isready':
            return "readyok"
        
        elif cmd == 'ucinewgame':
            self.board.reset()
            return None
            
        elif cmd == 'position':
            self._handle_position(tokens)
            return None
            
        elif cmd == 'go':
            # Run in a separate thread/way if needed? 
            # For simplicity in this proxy, we might block, but UCI engines shouldn't usually block forever.
            # But "go" usually expects a "bestmove" eventual response.
            best_move = self.engine.get_ai_move(self.board, self._get_game_pgn())
            if best_move:
                return f"bestmove {best_move}"
            else:
                return "bestmove 0000" # Null move or resign indication if failed
        
        elif cmd == 'quit':
            return None
            
        return None

    def _handle_position(self, tokens):
        # Format: position [startpos | fen <fenstring>] [moves <move1> ... <moveN>]
        if 'startpos' in tokens:
            self.board.reset()
            moves_idx = tokens.index('moves') + 1 if 'moves' in tokens else -1
            if moves_idx > 0:
                for move_uci in tokens[moves_idx:]:
                    try:
                        self.board.push(chess.Move.from_uci(move_uci))
                    except ValueError:
                        pass # Ignore invalid moves in history for robustness
        elif 'fen' in tokens:
            fen_part = []
            moves_idx = -1
            if 'moves' in tokens:
                moves_idx = tokens.index('moves')
                fen_part = tokens[tokens.index('fen')+1 : moves_idx]
            else:
                fen_part = tokens[tokens.index('fen')+1:]
            
            fen_str = " ".join(fen_part)
            try:
                self.board.set_fen(fen_str)
            except ValueError:
                log_game(self.game_logger, f"Invalid FEN received: {fen_str}")

            if moves_idx > 0:
                 for move_uci in tokens[moves_idx+1:]:
                    try:
                        self.board.push(chess.Move.from_uci(move_uci))
                    except ValueError:
                        pass

    def _get_game_pgn(self):
        # Construct PGN from board move stack
        # python-chess board.move_stack contains the history
        # We can reconstruct a simple PGN string
        
        # Simpler manual construction if library fails or for robust fallback
        return " ".join([m.uci() for m in self.board.move_stack])


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
