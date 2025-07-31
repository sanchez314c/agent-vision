# Installation

## Prerequisites

- Python 3.9 or higher
- pip package manager
- An API key for at least one supported provider:
  - **Z.ai / ZhipuAI**: Get a key from [Z.ai](https://z.ai) for GLM vision models
  - **Ollama**: Install [Ollama](https://ollama.ai) locally (no API key needed)
  - **Anthropic**: Get a key from [Anthropic](https://console.anthropic.com) for Claude models
  - **OpenAI**: Get a key from [OpenAI](https://platform.openai.com) for GPT-4V

### Platform-Specific Requirements

**Linux:**
- `xdotool` for desktop automation: `sudo apt install xdotool`
- X11 display server (Wayland may require XWayland)
- Optional: `scrot` or `gnome-screenshot` for screen capture fallback

**macOS:**
- Accessibility permissions (System Preferences > Privacy & Security > Accessibility)
- Screen Recording permissions
- Optional: `cliclick` for precise mouse control: `brew install cliclick`

**Windows:**
- PowerShell 5.1+ (included with Windows 10/11)
- No additional system dependencies required

## Quick Start

```bash
# Clone the repository
git clone https://github.com/sanchez314c/agent-vision.git
cd agent-vision

# Install core dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Set your API key (pick one)
export ZAI_API_KEY='your-key-here'          # Z.ai GLM models
export ANTHROPIC_API_KEY='your-key-here'    # Anthropic Claude
export OPENAI_API_KEY='your-key-here'       # OpenAI GPT-4V

# Run with interactive model selection
python src/app.py

# Or specify provider and model directly
python src/app.py --provider zhipu --model glm-4.6v
python src/app.py --provider ollama --model llava
```

## Voice Features (Optional)

Voice control requires additional audio dependencies. Install them with Poetry:

```bash
poetry install --with audio
```

Or install manually with pip:

```bash
pip install openai-whisper sounddevice soundfile torch torchaudio
```

Voice-enabled entry points:

```bash
python src/agentvision_voice.py          # Voice-controlled with continuous listening
python src/conversational_agent.py       # Voice-controlled conversational interface
```

## Using Ollama (Local Models)

Ollama lets you run vision models locally with no API key and no data leaving your machine.

```bash
# Install Ollama (https://ollama.ai)
# Pull a vision-capable model
ollama pull llava

# Start Ollama (if not already running)
ollama serve

# Run AgentVISION with Ollama
python src/app.py --provider ollama --model llava
```

Custom Ollama URL (if not running on localhost):

```bash
export OLLAMA_BASE_URL='http://192.168.1.100:11434'
```

## Checking Provider Status

```bash
# See which providers are configured and available
python src/app.py --status

# List all available vision models across all providers
python src/app.py --list
```

## Building an Executable

```bash
# Build a standalone binary
./scripts/utilities/compile-build-dist.sh --quick
```

The compiled binary will be placed in `dist/`.

## Configuration Reference

All configuration is done through environment variables. See `.env.example` for the full list:

| Variable | Required | Description |
|----------|----------|-------------|
| `ZAI_API_KEY` | No* | Z.ai / ZhipuAI GLM API key |
| `ANTHROPIC_API_KEY` | No* | Anthropic Claude API key |
| `OPENAI_API_KEY` | No* | OpenAI API key |
| `OLLAMA_BASE_URL` | No | Custom Ollama URL (default: http://localhost:11434) |
| `WHISPER_MODEL` | No | Whisper model size: tiny, base, small, medium, large |
| `SCREENSHOT_QUALITY` | No | JPEG quality 1-100 (default: 75) |
| `AUTOMATION_CLICK_DELAY` | No | Delay between automation actions in seconds (default: 0.5) |

*At least one AI provider API key or a running Ollama instance is required.

## Troubleshooting

**"No models available"** - No providers are configured. Set at least one API key or start Ollama.

**Screenshot capture fails on Linux** - Install `xdotool` and ensure X11 is running. On Wayland, you may need XWayland or `gnome-screenshot`.

**Permission denied on macOS** - Grant Accessibility and Screen Recording permissions in System Preferences > Privacy & Security.

**PyAutoGUI fails** - On Linux, install `python3-tk` and `python3-dev`: `sudo apt install python3-tk python3-dev`
