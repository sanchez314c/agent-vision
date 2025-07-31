# Deployment

## Deployment Options

AgentVISION runs on the user's desktop -- it needs direct access to the screen, mouse, and keyboard. There is no server component. Deployment means installing and running on the target machine.

### Option 1: Run from Source (Recommended for Development)

```bash
git clone https://github.com/sanchez314c/agent-vision.git
cd agent-vision
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python src/app.py
```

### Option 2: Standalone Binary

Build a self-contained executable using PyInstaller:

```bash
./scripts/utilities/compile-build-dist.sh --quick
# Binary appears in dist/
```

Distribute the binary -- users don't need Python installed.

### Option 3: Platform Run Scripts

Use the included convenience scripts:

```bash
# Linux
./run-source-linux.sh

# macOS
./run-source-mac.sh

# Windows
run-source-windows.bat
```

## Environment Setup

### Required

At least one AI provider must be configured:

```bash
# Pick one (or more)
export ZAI_API_KEY='your-key'          # Z.ai GLM models
export ANTHROPIC_API_KEY='your-key'    # Anthropic Claude
export OPENAI_API_KEY='your-key'       # OpenAI GPT-4V
# Or just have Ollama running locally (no key needed)
```

### Optional

```bash
export OLLAMA_BASE_URL='http://localhost:11434'  # Custom Ollama URL
export WHISPER_MODEL='base'                       # Whisper model size
export SCREENSHOT_QUALITY='75'                    # JPEG quality 1-100
export AUTOMATION_CLICK_DELAY='0.5'               # Delay between actions
```

## Platform Requirements

### Linux
- X11 display server (Wayland requires XWayland)
- `xdotool`: `sudo apt install xdotool`
- Optional: `scrot` or `gnome-screenshot`
- Optional: `python3-tk python3-dev` for PyAutoGUI

### macOS
- Accessibility permissions (System Preferences > Privacy & Security)
- Screen Recording permissions
- Optional: `brew install cliclick`

### Windows
- PowerShell 5.1+ (included with Windows 10/11)
- No additional system packages needed

## Voice Features

Voice control requires extra audio dependencies:

```bash
pip install openai-whisper sounddevice soundfile torch torchaudio
```

Voice-enabled entry points:
- `python src/agentvision_voice.py` -- continuous listening mode
- `python src/conversational_agent.py` -- conversational interface

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | API keys and runtime settings (copy from `.env.example`) |
| `config/development/vision_config.yaml` | Vision, automation, audio, UI, and security settings |

## Security Notes

- Store API keys in `.env` or environment variables only. Never commit them.
- Set `.env` file permissions to `600` (owner read/write only).
- AgentVISION requires broad system permissions (screen capture, input simulation). Run on trusted machines only.
- Review the [Security Policy](../SECURITY.md) for full details.

## Verifying the Deployment

```bash
# Check which providers are configured
python src/app.py --status

# List available vision models
python src/app.py --list

# Run interactively
python src/app.py
```
