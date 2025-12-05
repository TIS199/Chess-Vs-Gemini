# Gemini UCI Chess Engine

A robust UCI (Universal Chess Interface) chess engine that acts as a proxy to Google's Gemini models. This allows you to play against Gemini 3.0 Pro (and other models) using any standard chess GUI like Arena, Fritz, or BanksiaGUI.

## Features

- **UCI Compatible**: Implements the UCI protocol for seamless integration with chess software.
- **Gemini 2.5/3.0 Support**: Fully compatible with `gemini-2.5-pro` (recommended for free tier) and `gemini-3-pro-preview`.
- **Thinking Config**: Automatically enables "thinking" mode for Gemini 3 models (requires Tier 1 account).
- **Rate Limiting**: Built-in smart rate limiting to respect API quotas (defaults to conservative strict limits).
- **Resilient**: Handles illegal move retries, API errors, and network issues gracefully.
- **Cross-Platform**: Runs on Windows, Linux, and macOS.

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/chess-vs-gemini.git
   cd chess-vs-gemini
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Create Config File**
   Copy `config.example.json` to `config.json`:
   ```bash
   cp config.example.json config.json
   ```

2. **Edit `config.json`**
   Open `config.json` and add your Google Gemini API key:
   ```json
   {
       "api_key": "YOUR_ACTUAL_API_KEY_HERE",
       "model_name": "gemini-2.5-pro",
       "host": "0.0.0.0",
       "port": 8080,
       "min_move_delay_seconds": 0
   }
   ```
   *Note: `config.json` is git-ignored to keep your API key secure.*

## Usage

1. **Start the Engine Server**
   ```bash
   python main.py
   ```
   The server will start listening on port 8080 (by default).

2. **Connect your Chess GUI**
   - **Network Engine**: If your GUI supports connecting to a specific IP/Port, connect to `localhost:8080`.
   - **Local Proxy** (For GUIs that only run .exe files): You may need a small adapter script to bridge standard input/output to the TCP socket, or simply run the engine in a customized wrapper.
   
   *Tip: For testing, you can simply use `telnet localhost 8080` and type UCI commands.*

## Development

- **Run Server**: `python main.py`
- **Run Tests**: 
  - `python test_engine.py` (Unit tests)
  - `python test_integration.py` (Integration tests)
- **Verify Client**: `python verify_client.py` - Runs a quick diagnostic check against a running server.

---

## Contribution
   Contributions are welcome ❤️ ! Please open an issue or submit a pull request.

---

**Built with ❤️ using Google Gemini 3 Pro and AntiGravity**