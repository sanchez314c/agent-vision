# Tech Stack

## Language & Runtime

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.9+ | Core application language |
| asyncio | stdlib | Async I/O throughout the codebase |

## AI & Vision

| Package | Version | Purpose |
|---------|---------|---------|
| anthropic | 0.40+ | Claude API client for vision analysis and computer-use |
| openai | 1.0+ | OpenAI GPT-4V API client |
| httpx | 0.25+ | Async HTTP client for Ollama and Z.ai API calls |
| openai-whisper | 20230918+ | Local speech-to-text (optional) |
| torch | 2.2.2+ | ML runtime for Whisper and Sesame CSM (optional) |

## Screen Capture & Image Processing

| Package | Version | Purpose |
|---------|---------|---------|
| mss | 9.0.1+ | Cross-platform screenshot capture (primary method) |
| pillow | 10.0+ | Image resizing, compression, format conversion |
| opencv-python | 4.8+ | Computer vision utilities |
| numpy | 1.24+ | Array operations for image processing |
| pyscreenshot | 3.1+ | Fallback screenshot method |

## Desktop Automation

| Package | Version | Purpose |
|---------|---------|---------|
| pyautogui | 0.9.54+ | Cross-platform mouse/keyboard control (fallback) |
| pynput | 1.7.6+ | Low-level input monitoring and control (fallback) |

Platform-native tools (not Python packages):
- **macOS**: AppleScript (`osascript`), `cliclick`
- **Linux**: `xdotool`, `xte`
- **Windows**: PowerShell `SendKeys`, `mouse_event` via Win32 API

## Configuration & Utilities

| Package | Version | Purpose |
|---------|---------|---------|
| python-dotenv | 1.0+ | `.env` file loading |
| pyyaml | 6.0+ | YAML config file parsing |
| structlog | 23.0+ | Structured logging |
| tenacity | 8.0+ | Retry logic with backoff |
| click | 8.1+ | CLI argument parsing |

## Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| black | 23.0+ | Code formatting (100 char line length) |
| isort | 5.12+ | Import sorting (black profile) |
| flake8 | 6.0+ | Linting |
| mypy | 1.5+ | Type checking (`ignore_missing_imports = true`) |
| pytest | 7.4+ | Test runner |
| pytest-asyncio | 0.21+ | Async test support (`asyncio_mode = "auto"`) |
| pyinstaller | 6.0+ | Standalone executable packaging |

## CI/CD

- **GitHub Actions**: Test matrix across Python 3.9/3.10/3.11 on Ubuntu, Windows, macOS
- **Security scanning**: `safety` (dependency audit) + `bandit` (code analysis)
- **Coverage**: Codecov integration

## Architecture Layers

```
Provider Layer     anthropic, openai, httpx (Z.ai, Ollama)
Input Layer        openai-whisper, sounddevice, soundfile
Vision Layer       mss, pillow, opencv-python
Automation Layer   pyautogui, pynput, platform-native tools
Config Layer       python-dotenv, pyyaml, structlog
```
