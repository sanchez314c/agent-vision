# Development

## Tech Stack

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| Language | Python | 3.9+ | Core application |
| AI Vision | Anthropic Claude, OpenAI GPT-4V, Z.ai GLM, Ollama | Various | Screen analysis and action planning |
| Speech | OpenAI Whisper | Latest | Voice command transcription |
| Speech Gen | Sesame AI CSM | 1B | Speech synthesis (optional) |
| ML Runtime | PyTorch | 2.2.2+ | Audio processing, model inference |
| Automation | PyAutoGUI, pynput | 0.9.54+ | Desktop mouse/keyboard control |
| Screen Capture | MSS | 9.0.1+ | Cross-platform screenshot |
| HTTP | httpx | 0.25+ | Async API communication |
| Config | python-dotenv, PyYAML | Latest | Environment and file-based config |
| Logging | structlog | 23.0+ | Structured logging |
| Build | PyInstaller | 6.0+ | Standalone executable packaging |

## Development Setup

```bash
# Clone and enter the project
git clone https://github.com/sanchez314c/agent-vision.git
cd agent-vision

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install all dependencies
pip install -r requirements.txt

# Install dev tools
pip install pytest pytest-asyncio pytest-cov black isort flake8 mypy

# Install audio dependencies (optional)
pip install openai-whisper sounddevice soundfile torch torchaudio

# Copy environment config
cp .env.example .env
# Add your API keys to .env
```

## Code Quality

The project enforces consistent code style with these tools:

```bash
# Format code (100 char line length, Black profile)
black src/ tests/

# Sort imports (Black-compatible)
isort src/ tests/

# Lint
flake8 src/ tests/

# Type checking (ignore_missing_imports = true)
mypy src/
```

Configuration lives in `pyproject.toml`:
- Line length: 100 characters
- Target Python versions: 3.9, 3.10, 3.11
- isort profile: black
- mypy: `ignore_missing_imports = true`

## Testing

```bash
# Run all tests
pytest

# Run unit tests only
pytest tests/unit/

# Run with coverage
pytest --cov=src --cov-report=xml

# Run a specific test file
pytest tests/unit/test_integration.py
```

Tests use `pytest-asyncio` with `asyncio_mode = "auto"`. External APIs are mocked in unit tests.

### Test Structure

```
tests/
  test_voice_metal.py          # Voice/metal integration tests
  test_quick_validation.py     # Quick smoke tests
  unit/
    test_screenshot_fix.py     # Screenshot coordinate fix tests
    test_real_automation.py    # Automation module tests
    test_integration.py        # Integration tests
    test_full_pipeline.py      # End-to-end pipeline tests
    test_calculator_fix.py     # Calculator automation tests
    test_working_system.py     # System validation tests
```

## Project Structure

```
src/
  app.py                       # Main entry point (recommended)
  agent_vision.py              # Alternative entry point
  conversational_agent.py      # Voice-controlled conversational interface
  agentvision_voice.py         # Voice-controlled continuous listening
  agentvision_complete.py      # Complete automation system
  task_orchestrator.py         # Multi-step task orchestration
  loop.py                      # Main automation loop
  voice_input.py               # Voice input handling
  core/
    providers.py               # Multi-provider AI abstraction
    vision_ai.py               # Vision analysis (Anthropic/OpenAI direct)
    automation.py              # Cross-platform desktop automation
    screenshot.py              # Screen capture with compression
    audio_ai.py                # Whisper + Sesame CSM audio
    coordinate_fix.py          # Coordinate scaling for high-res screens
    files_api.py               # Anthropic Files API integration
    simple_vision.py           # Simplified vision wrapper
    working_automation.py      # Proven automation patterns
  agents/
    desktop_agent.py           # Basic desktop automation agent
    enhanced_agent.py          # Full-featured agent with tool use
  tools/
    computer.py                # Computer control tool (click, type, screenshot)
    edit.py                    # File editing tool
    bash.py                    # Shell command execution tool
    base.py                    # Base tool class
    collection.py              # Tool collection management
    groups.py                  # Tool grouping
    run.py                     # Tool execution
    anthropic_tools.py         # Anthropic-specific tool definitions
  operate/
    operate.py                 # Core OS operation logic
    config.py                  # OS-specific configuration
    main.py                    # Operate module entry point
    exceptions.py              # Custom exceptions
    utils/
      screenshot.py            # Screenshot utilities
      ocr.py                   # OCR processing
      label.py                 # UI label detection
      operating_system.py      # OS detection
      style.py                 # Output styling
      misc.py                  # Miscellaneous utilities
    models/
      prompts.py               # AI prompt templates
      apis.py                  # API interaction models
      weights/best.pt          # Pre-trained detection weights
config/
  project.yml                  # Serena project config
  development/
    vision_config.yaml         # Vision pipeline configuration
scripts/
  run-source-linux.sh          # Linux run script
  run-source-macos.sh          # macOS run script
  run-source-windows.bat       # Windows run script
  build-linux.sh               # Linux build script
  utilities/
    compile-build-dist.sh      # PyInstaller build script
tests/
  unit/                        # Unit tests with mocked APIs
```

## Building Executables

```bash
# Quick build (single platform)
./scripts/compile-build-dist.sh --quick

# The CI pipeline builds for Linux, macOS, and Windows
# See .github/workflows/ci.yml for the full matrix
```

## CI Pipeline

The project uses GitHub Actions (`.github/workflows/ci.yml`) with:

- **Test job**: Runs on Ubuntu, Windows, macOS across Python 3.9, 3.10, 3.11. Checks formatting (black, isort), linting (flake8), types (mypy), and tests (pytest with coverage).
- **Build job**: Builds standalone executables per platform using PyInstaller.
- **Security job**: Runs `safety` and `bandit` for dependency and code security scanning.

## Adding a New Provider

1. Create a new class extending `AIProvider` in `src/core/providers.py`
2. Implement `provider_type`, `list_models()`, and `chat_with_vision()`
3. Add the provider type to the `ProviderType` enum
4. Register the provider class in `ProviderManager._initialize_providers()`
5. Add the environment variable key to `ProviderManager.ENV_KEYS`

## Action Format

The AI responds with inline action tags that get parsed and executed:

```
[ACTION: click(x, y)]          # Click at pixel coordinates
[ACTION: type("text")]         # Type text at cursor
[ACTION: key("return")]        # Press a key
[ACTION: open("AppName")]      # Open an application
```

Multiple actions in a single response are executed sequentially with a 0.3s delay between them.
