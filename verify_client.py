import socket
import time
import threading
import sys

def verify_server():
    host = '127.0.0.1'
    port = 8080
    
    print(f"Connecting to {host}:{port}...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        
        # Test 1: Handshake
        s.sendall(b"uci\n")
        response = s.recv(1024).decode()
        print(f"Server Response to 'uci':\n{response}")
        if "id name Gemini" in response and "uciok" in response:
            print("PASS: UCI Handshake")
        else:
            print("FAIL: UCI Handshake")

        # Test 2: Ready Check
        s.sendall(b"isready\n")
        response = s.recv(1024).decode()
        print(f"Server Response to 'isready':\n{response.strip()}")
        if "readyok" in response:
            print("PASS: Ready Key")
        else:
            print("FAIL: Ready Key")
            
        # Test 3: Position Command (Update State)
        s.sendall(b"position startpos moves e2e4\n")
        # No response expected
        print("PASS: Position Command Sent")
        
        # Test 4: Go Command - Live Test
        print("Testing 'go' command (Live API Call)...")
        # Send a simple position to make it easy for Gemini
        s.sendall(b"position startpos moves e2e4\n")
        s.sendall(b"go\n")
        
        # We need to wait for response. It might take time due to rate limits or API latency.
        # Set a generous timeout for this test
        s.settimeout(60.0) 
        response = s.recv(1024).decode()
        print(f"Server Response to 'go':\n{response.strip()}")
        
        if "bestmove" in response:
            print("PASS: Gemini generated a move!")
        else:
            print("FAIL: No bestmove received.")
            
        s.sendall(b"quit\n")
        s.close()
        
    except ConnectionRefusedError:
        print("FAIL: Connection Refused. Is the server running?")
    except Exception as e:
        print(f"FAIL: {e}")

if __name__ == "__main__":
    verify_server()


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
