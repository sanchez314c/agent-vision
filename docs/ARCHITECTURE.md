# Architecture

## Overview

AgentVISION is a multi-provider AI desktop automation system. It captures screenshots, sends them to vision-capable AI models for analysis, and executes desktop actions (clicks, typing, key presses) based on the AI's response. The system supports voice input via OpenAI Whisper and speech generation via Sesame AI CSM.

## System Architecture

```
Provider Layer:      Z.ai (GLM) | Ollama (local) | Anthropic | OpenAI
                              |
Input Layer:         Voice (Whisper) | Text CLI | API
                              |
Vision Processing:   Screenshot Capture -> AI Vision Analysis -> Action Planning
                              |
Automation Layer:    Click/Type Actions | Key Commands | App Control
                              |
Platform Layer:      macOS (AppleScript) | Windows (Win32/PowerShell) | Linux (xdotool/X11)
```

## Core Components

### Entry Point (`src/app.py`)

The main application. Initializes the `ProviderManager`, handles CLI argument parsing (`--list`, `--status`, `--provider`, `--model`), runs interactive model selection, and enters the chat loop. Contains inline `ScreenCapture` and `Automation` classes for the primary flow, plus the `AgentVisionApp` class that manages conversation history and action parsing.

### Provider System (`src/core/providers.py`)

Abstract provider architecture with a unified `chat_with_vision()` interface.

- **`AIProvider`** - Abstract base class defining the provider contract
- **`OllamaProvider`** - Connects to a local Ollama instance via HTTP (`/api/tags`, `/api/chat`). Auto-detects vision-capable models (llava, minicpm-v). No API key required.
- **`ZhipuProvider`** - Connects to Z.ai Coding API at `api.z.ai`. Supports GLM-4.6V (vision), GLM-4 Plus/Air/Flash. Uses OpenAI-compatible message format.
- **`ProviderManager`** - Initializes all providers from environment variables, lists available models, handles provider selection and status reporting.
- **`ModelInfo`** dataclass tracks model capabilities (vision support, tool support, context window).

### Vision AI (`src/core/vision_ai.py`)

Higher-level vision analysis using Anthropic and OpenAI APIs directly (separate from the provider system). Provides:

- `analyze_screenshot()` - General screenshot analysis with base64 encoding
- `find_elements()` - UI element detection with coordinate extraction
- `detect_changes()` - Before/after screenshot comparison
- `get_computer_action()` - Anthropic computer-use tool integration (Claude 3.7+)
- `analyze_multiple_images()` - Multi-image analysis via Files API
- `analyze_document()` - PDF/document analysis with citations
- `extract_text()` - OCR-style text extraction from screenshots
- `get_next_action()` - Task-aware next-action recommendation

Supports Claude's thinking mode (`enable_thinking`) for models that support it.

### Desktop Automation (`src/core/automation.py`)

Cross-platform automation with platform-specific implementations and Python library fallbacks.

- **Click** - macOS (AppleScript/cliclick), Linux (xdotool/xte), Windows (PowerShell mouse_event), fallback (pyautogui/pynput)
- **Type** - macOS (AppleScript keystroke), Linux (xdotool type), Windows (SendKeys), fallback (pyautogui/pynput)
- **Key Press** - Full key mapping per platform with modifier support
- **Key Combos** - Multi-key combinations (e.g., Ctrl+C)
- **Drag** - Start-to-end coordinate dragging per platform
- **Coordinate Scaling** - Fixes coordinate mismatch when AI sees compressed images but the actual screen is high-res

### Screenshot Capture (`src/core/screenshot.py`)

Cross-platform screen capture with compression.

- macOS: MSS library (primary), `screencapture` command (fallback)
- Linux: gnome-screenshot, scrot, ImageMagick import, xwd (in priority order)
- Windows: PowerShell System.Drawing
- Fallback: pyautogui, MSS
- Compression: Resize to `max_pixels` (default 768,000), LANCZOS resampling, JPEG quality control
- Utilities: base64 encoding, image info, screenshot cleanup

### Audio AI (`src/core/audio_ai.py`)

Dual-backend audio system.

- **Whisper** - Speech-to-text transcription with language detection, translation support, segment-level timestamps and confidence scores. Runs on CPU (MPS not fully supported by Whisper).
- **Sesame AI CSM** - Speech generation with multi-speaker support, conversation context, temperature control. Requires HuggingFace authentication. Falls back to sine wave placeholder if unavailable.
- **Conversation Turn** - Full pipeline: transcribe user audio, generate response text (placeholder for LLM integration), synthesize response audio, maintain conversation context.

### Agent Implementations (`src/agents/`)

- **`desktop_agent.py`** - Basic desktop automation agent
- **`enhanced_agent.py`** - Full-featured agent with computer-use tools

### Tool System (`src/tools/`)

Tool implementations for AI tool-use patterns:

- **`computer.py`** - Computer control tool (click, type, screenshot)
- **`edit.py`** - File editing tool
- **`bash.py`** - Shell command execution tool
- **`base.py`** - Base tool class
- **`collection.py`** - Tool collection management
- **`groups.py`** - Tool grouping
- **`run.py`** - Tool execution

### Operate Module (`src/operate/`)

Operating system interaction layer with its own config, exceptions, and utilities:

- **`operate.py`** - Core OS operation logic
- **`config.py`** - OS-specific configuration
- **`utils/screenshot.py`** - Screenshot utilities
- **`utils/ocr.py`** - OCR processing
- **`utils/label.py`** - UI label detection
- **`utils/operating_system.py`** - OS detection and platform-specific behavior
- **`models/prompts.py`** - AI prompt templates
- **`models/apis.py`** - API interaction models
- **`models/weights/best.pt`** - Pre-trained model weights for element detection

## Data Flow

1. User provides input (text CLI or voice via Whisper)
2. System captures a screenshot using MSS/platform tools
3. Screenshot is compressed and base64-encoded
4. Screenshot + user message sent to selected AI provider via `chat_with_vision()`
5. AI response is parsed for action tags: `[ACTION: click(x, y)]`, `[ACTION: type("text")]`, etc.
6. Actions are executed sequentially via the platform-specific automation layer
7. Loop repeats for next user input

## Configuration

- **Environment Variables**: `ZAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `OLLAMA_BASE_URL`
- **Config Files**: `config/development/vision_config.yaml`, `.env`
- **Runtime Args**: `--provider`, `--model`, `--list`, `--status`

## Dependencies

| Category | Package | Purpose |
|----------|---------|---------|
| AI | anthropic, openai, httpx | API clients for vision models |
| Vision | pillow, opencv-python, mss | Image processing and capture |
| Automation | pyautogui, pynput | Desktop control |
| Audio | openai-whisper, torch, torchaudio | Speech recognition and generation |
| Utils | structlog, pyyaml, python-dotenv | Logging, config, environment |
