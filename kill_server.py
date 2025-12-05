import socket

def kill_server():
    host = '127.0.0.1'
    port = 8080
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect((host, port))
        s.sendall(b"quit\n")
        print("Sent quit.")
        s.close()
    except Exception as e:
        print(f"Could not connect (server likely down): {e}")

if __name__ == "__main__":
    kill_server()


# ================================================
# Copyright (c) 2025 TIS199
# Licensed under the GNU General Public License v3.0
# GitHub: https://github.com/TIS199
# ================================================
