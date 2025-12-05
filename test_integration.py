"""
Integration tests for Chess-Vs-Gemini UCI server.
Tests the full server-client interaction without making live API calls.
"""
import unittest
import socket
import threading
import time
import json
import os
from unittest.mock import MagicMock, patch
from uci_server import UCIServer
from engine import ChessEngine


class TestIntegration(unittest.TestCase):
    
    @patch('google.genai.Client')
    def test_full_server_client_flow(self, MockClient):
        """Test complete UCI handshake and command flow"""
        
        # Mock the AI engine to return a fixed move
        mock_client_instance = MockClient.return_value
        mock_response = MagicMock()
        mock_response.text = "e7e5"
        mock_client_instance.models.generate_content.return_value = mock_response
        
        # Create engine and server
        engine = ChessEngine("fake_api_key", "gemini-flash")
        server = UCIServer("127.0.0.1", 8081, engine)
        
        # Start server in background thread
        server_thread = threading.Thread(target=server.start, daemon=True)
        server_thread.start()
        
        # Give server time to start
        time.sleep(0.5)
        
        try:
            # Connect as client
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('127.0.0.1', 8081))
            client.settimeout(5.0)
            
            # Test 1: UCI handshake
            client.sendall(b"uci\n")
            response = client.recv(1024).decode()
            self.assertIn("id name Gemini", response)
            self.assertIn("uciok", response)
            
            # Test 2: Ready check
            client.sendall(b"isready\n")
            response = client.recv(1024).decode()
            self.assertIn("readyok", response)
            
            # Test 3: New game
            client.sendall(b"ucinewgame\n")
            time.sleep(0.1)
            
            # Test 4: Position command
            client.sendall(b"position startpos moves e2e4\n")
            time.sleep(0.1)
            
            # Test 5: Go command (mocked, should be fast)
            with patch('time.sleep', return_value=None):  # Skip rate limiting delay
                client.sendall(b"go\n")
                response = client.recv(1024).decode()
                self.assertIn("bestmove", response)
            
            # Test 6: Quit
            client.sendall(b"quit\n")
            client.close()
            
        except Exception as e:
            self.fail(f"Integration test failed: {e}")
        finally:
            server.running = False
            if server.server_socket:
                try:
                    server.server_socket.close()
                except:
                    pass

    def test_config_loading(self):
        """Test that config.json loads correctly"""
        config_path = "config.json"
        self.assertTrue(os.path.exists(config_path), "config.json must exist")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        self.assertIn("api_key", config)
        self.assertIn("model_name", config)
        self.assertIn("host", config)
        self.assertIn("port", config)
        
    @patch('google.genai.Client')
    def test_invalid_move_handling(self, MockClient):
        """Test that engine handles invalid UCI strings gracefully"""
        mock_client_instance = MockClient.return_value
        
        # Mock returns garbage first, then valid move
        r1 = MagicMock()
        r1.text = "This is not a valid move at all!"
        r2 = MagicMock()
        r2.text = "e2e4"
        
        mock_client_instance.models.generate_content.side_effect = [r1, r2]
        
        engine = ChessEngine("fake_key", "gemini-flash")
        
        import chess
        board = chess.Board()
        
        with patch('time.sleep', return_value=None):
            move = engine.get_ai_move(board, "")
        
        # Should eventually get valid move after retry
        self.assertEqual(move, "e2e4")


if __name__ == '__main__':
    unittest.main()


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
