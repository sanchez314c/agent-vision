# AgentVISION

![Status](https://img.shields.io/badge/status-WORKING-brightgreen)
![Version](https://img.shields.io/badge/version-1.0.1-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

Multi-provider AI desktop automation system. It captures your screen, sends it to a vision-capable AI model, and executes the actions the AI decides on -- clicks, typing, key presses, opening apps. Supports voice commands via OpenAI Whisper.

Works with Z.ai (GLM), Ollama (local models), Anthropic (Claude), and OpenAI (GPT-4V).

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set an API key (pick one)
export ZAI_API_KEY='your-key'           # Z.ai GLM models
export ANTHROPIC_API_KEY='your-key'     # Claude
# Or just run Ollama locally (no key needed)

# Run it
python src/app.py
```

That gives you an interactive model picker, then drops into a chat where you tell the AI what to do and it does it.

```bash
# Or specify provider and model directly
python src/app.py --provider ollama --model llava
python src/app.py --provider zhipu --model glm-4.6v

# Check what's available
python src/app.py --list
python src/app.py --status
```

## What It Does

- **Sees your screen** - Takes screenshots via MSS, compresses them, sends to AI
- **Understands context** - AI analyzes what's on screen and plans actions
- **Controls your desktop** - Clicks, types, presses keys, opens apps via PyAutoGUI/xdotool/AppleScript
- **Voice commands** (optional) - Say what you want, Whisper transcribes, AI executes
- **Cross-platform** - macOS, Windows, Linux with platform-specific automation backends

## Voice Control

```bash
# Install audio dependencies
pip install openai-whisper sounddevice soundfile torch torchaudio

# Run with voice
python src/agentvision_voice.py
```

## Tech Stack

- **AI Providers**: Z.ai GLM, Ollama, Anthropic Claude, OpenAI GPT-4V
- **Speech**: OpenAI Whisper (local), Sesame AI CSM (speech generation)
- **Automation**: PyAutoGUI + platform-native tools (xdotool, AppleScript, PowerShell)
- **Screen Capture**: MSS with LANCZOS compression
- **Runtime**: Python 3.9+, asyncio throughout

## Project Structure

```
src/
  app.py                  # Main entry point with provider selection
  core/
    providers.py          # Multi-provider abstraction (Ollama, Z.ai, etc.)
    vision_ai.py          # Vision analysis with Anthropic/OpenAI
    automation.py         # Cross-platform desktop control
    screenshot.py         # Screen capture with compression
    audio_ai.py           # Whisper + CSM audio processing
  agents/                 # High-level agent implementations
  tools/                  # AI tool-use implementations (computer, edit, bash)
  operate/                # OS interaction layer with OCR and label detection
```

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development](docs/DEVELOPMENT.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

## Author

**J. Michaels** - [github.com/sanchez314c](https://github.com/sanchez314c)

## License

MIT - See [LICENSE](LICENSE)
