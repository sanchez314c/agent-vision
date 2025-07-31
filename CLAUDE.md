# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AgentVISION is a multi-provider AI desktop automation system that uses vision models to understand screen content and execute actions. It supports Ollama (local) and Z.ai (ZhipuAI GLM) providers with dynamic model selection.

## Quick Start

```bash
# Set up API key for Z.ai
export ZAI_API_KEY='your-key'          # For Z.ai GLM models (Coding API)
# Ollama needs no key - just have it running locally

# Install dependencies
pip install -r requirements.txt

# Run with interactive model selection
python src/app.py

# Or specify provider and model directly
python src/app.py --provider zhipu --model glm-4.6v  # Z.ai GLM with vision
python src/app.py --provider ollama --model llava    # Local Ollama model

# List all available models
python src/app.py --list

# Show provider status
python src/app.py --status
```

## Build and Development Commands

```bash
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-audio.txt  # For voice features (Whisper)

# Testing
pytest                               # Run all tests
pytest tests/unit/                   # Unit tests only
pytest --cov=src --cov-report=xml    # With coverage

# Code quality (100 char line length)
black src/ tests/
isort src/ tests/
flake8 src/ tests/
mypy src/

# Build executable
./scripts/utilities/compile-build-dist.sh --quick
```

## Architecture

```
Provider Layer:      Z.ai (GLM) | Ollama (local)
                              ↓
Input Layer:         Voice (Whisper) | Text | API
                              ↓
Vision Processing:   Screenshot Capture → AI Vision Analysis → Action Planning
                              ↓
Automation Layer:    Click/Type Actions | Key Commands | App Control
                              ↓
Platform Layer:      macOS (AppleScript) | Windows (Win32) | Linux (X11/Wayland)
```

### Key Components

- **`src/app.py`** - Main entry point with multi-provider support and interactive model selection

- **`src/core/providers.py`** - Provider abstraction layer:
  - `ProviderManager` - Manages all providers and model discovery
  - `OllamaProvider`, `ZhipuProvider`
  - Dynamic model listing from each provider's API
  - Unified `chat_with_vision()` interface

- **`src/core/`** - Core functionality:
  - `vision_ai.py` - Vision AI integration
  - `automation.py` - Cross-platform PyAutoGUI automation
  - `screenshot.py` - MSS-based screen capture with compression
  - `audio_ai.py` - Whisper integration for speech-to-text

- **`src/agents/`** - High-level agent implementations:
  - `desktop_agent.py` - Basic desktop automation agent
  - `enhanced_agent.py` - Full-featured agent with computer-use tools

- **`src/tools/`** - Tool implementations for AI tool-use:
  - `computer.py` - Computer control (click, type, screenshot)
  - `edit.py` - File editing tool
  - `bash.py` - Shell command execution

### Entry Points

| Script | Purpose |
|--------|---------|
| `src/app.py` | **Recommended** - Multi-provider with model selection |
| `./run-source-linux.sh` | Linux convenience wrapper |
| `src/conversational_agent.py` | Voice-controlled conversational interface |
| `src/agentvision_voice.py` | Voice-controlled with continuous listening |
| `RUN_THIS.py` | Legacy quick demo (Anthropic only) |

## Configuration

Environment variables:
- `ZAI_API_KEY` - Z.ai/ZhipuAI GLM models (uses Coding API at api.z.ai)
- `OLLAMA_BASE_URL` - Custom Ollama URL (default: http://localhost:11434)

## Supported Models (Vision)

| Provider | Models |
|----------|--------|
| Z.ai | GLM 4.6V (vision-capable), GLM 4 Plus/Air/Flash |
| Ollama | LLaVA, MiniCPM-V, any local vision model |

## Code Conventions

- **Line length**: 100 characters (pyproject.toml)
- **Formatting**: Black with isort (black profile)
- **Type hints**: mypy with `ignore_missing_imports = true`
- **Async**: Extensive asyncio usage throughout
- **Platform handling**: `src/operate/` for platform-specific code

## Key Patterns

The `ProviderManager` class handles multi-provider support:
1. Auto-discovers configured providers from environment variables
2. Lists available models from each provider's API
3. Provides unified interface for all providers via `chat_with_vision()`

The automation loop: Screenshot → AI analysis → Parse actions → Execute via PyAutoGUI → Repeat

Action format in AI responses:
```
[ACTION: click(x, y)]
[ACTION: type("text")]
[ACTION: key("return")]
[ACTION: open("AppName")]
```

## Testing Notes

- Tests in `tests/unit/` mock external APIs
- `pytest-asyncio` with `asyncio_mode = "auto"`
- CI runs on Python 3.9-3.11 across macOS, Windows, Ubuntu
