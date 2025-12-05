import unittest
from unittest.mock import MagicMock, patch
import chess
import time
from engine import ChessEngine

class TestChessEngine(unittest.TestCase):
    @patch('google.genai.Client')
    def test_rate_limiting(self, MockClient):
        # Setup Mock
        mock_client_instance = MockClient.return_value
        # Mock response to always return "e2e4"
        mock_response = MagicMock()
        mock_response.text = "e2e4"
        mock_client_instance.models.generate_content.return_value = mock_response

        # Test "gemini-3-pro" (35s limit)
        engine = ChessEngine("fake_key", "gemini-3-pro")
        
        # Override _wait_for_rate_limit to just measure intended wait
        # But since _wait_for_rate_limit is called inside get_ai_move, we can check calls
        
        # 1. First call should be immediate
        move = engine.get_ai_move(chess.Board(), "")
        self.assertEqual(move, "e2e4")
        
        # 2. Check internal rate limit state
        self.assertAlmostEqual(engine.min_delay, 35.0)
        self.assertTrue(engine.last_request_time > 0)
        
    @patch('google.genai.Client')
    def test_illegal_move_retry(self, MockClient):
        mock_client_instance = MockClient.return_value
        
        # Sequence: Illegal Move, Illegal Move, Legal Move
        r1 = MagicMock(); r1.text = "illegal_move"
        r2 = MagicMock(); r2.text = "a1a2" # Assume illegal
        r3 = MagicMock(); r3.text = "e2e4"
        
        mock_client_instance.models.generate_content.side_effect = [r1, r2, r3]
        
        engine = ChessEngine("fake_key", "gemini-flash") # 6s limit
        
        # Mock time.sleep to speed up test
        with patch('time.sleep', return_value=None):
            move = engine.get_ai_move(chess.Board(), "")
            
        self.assertEqual(move, "e2e4")
        self.assertEqual(mock_client_instance.models.generate_content.call_count, 3)

if __name__ == '__main__':
    unittest.main()


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
