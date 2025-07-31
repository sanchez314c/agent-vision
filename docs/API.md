# API Reference

## Provider Interface

All AI providers implement the `AIProvider` abstract base class from `src/core/providers.py`.

### AIProvider (Abstract Base Class)

```python
class AIProvider(ABC):
    def __init__(self, config: ProviderConfig): ...

    @property
    def provider_type(self) -> ProviderType: ...

    def list_models(self) -> List[ModelInfo]: ...

    async def chat_with_vision(
        self,
        model: str,
        messages: List[Dict],
        image_base64: Optional[str] = None,
        image_media_type: str = "image/jpeg",
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]: ...

    def is_available(self) -> bool: ...
```

### Return Format

`chat_with_vision()` returns a dict:

```python
{
    "text": "AI response text with optional [ACTION: ...] tags",
    "model": "model-id",
    "usage": {
        "input_tokens": 150,
        "output_tokens": 300,
    },
    "stop_reason": "stop",
}
```

### ProviderType Enum

```python
class ProviderType(Enum):
    OLLAMA = "ollama"
    ZHIPU = "zhipu"
```

> **Note:** Anthropic (Claude) and OpenAI (GPT-4V) are not part of the `ProviderManager` system. They are accessed directly through the `VisionAI` class in `src/core/vision_ai.py`, which provides functions like `analyze_screenshot()`, `find_elements()`, and `get_computer_action()`. See the [Vision AI Module](#vision-ai-module) section below for details.

### ModelInfo Dataclass

```python
@dataclass
class ModelInfo:
    id: str                    # Model identifier for API calls
    name: str                  # Display name
    provider: ProviderType     # Which provider owns this model
    supports_vision: bool      # Can process images
    supports_tools: bool       # Supports tool-use patterns
    context_window: int        # Max token context
    description: str = ""      # Human-readable description
```

## Providers

### OllamaProvider

Connects to a local Ollama instance. No API key required.

- **Base URL**: `OLLAMA_BASE_URL` env var or `http://localhost:11434`
- **Endpoints used**: `GET /api/tags` (model list), `POST /api/chat` (chat)
- **Vision detection**: Auto-detects vision-capable models by name (llava, minicpm-v)

### ZhipuProvider

Connects to Z.ai Coding API at `https://api.z.ai/api/coding/paas/v4`.

- **Auth**: Bearer token from `ZAI_API_KEY` env var
- **Format**: OpenAI-compatible chat completions
- **Vision model**: GLM-4.6V (sends images as `image_url` content blocks)
- **Other models**: GLM-4 Plus, GLM-4 Air, GLM-4 Flash (text only)

## ProviderManager

```python
class ProviderManager:
    def get_available_providers(self) -> List[Tuple[ProviderType, bool]]: ...
    def get_provider(self, provider_type: ProviderType) -> Optional[AIProvider]: ...
    def list_all_models(self, vision_only: bool = False) -> List[ModelInfo]: ...
    def get_default_model(self, vision_required: bool = True) -> Optional[Tuple[ProviderType, ModelInfo]]: ...
    def print_status(self) -> None: ...
```

## Vision AI Module

`src/core/vision_ai.py` provides direct Anthropic/OpenAI vision analysis (separate from the provider system):

| Function | Purpose |
|----------|---------|
| `analyze_screenshot()` | General screenshot analysis with base64 encoding |
| `find_elements()` | UI element detection with coordinate extraction |
| `detect_changes()` | Before/after screenshot comparison |
| `get_computer_action()` | Anthropic computer-use tool integration |
| `analyze_multiple_images()` | Multi-image analysis via Files API |
| `analyze_document()` | PDF/document analysis with citations |
| `extract_text()` | OCR-style text extraction |
| `get_next_action()` | Task-aware next-action recommendation |

## Action Tag Format

AI responses contain inline action tags parsed by `AgentVisionApp.parse_actions()`:

```
[ACTION: click(x, y)]           # Click at pixel coordinates
[ACTION: type("text")]          # Type text at cursor position
[ACTION: key("return")]         # Press a single key
[ACTION: open("AppName")]       # Open an application
```

Regex pattern: `\[ACTION:\s*(\w+)\(([^)]*)\)\]`

Multiple actions in one response execute sequentially with 0.3s delay.

## Automation Module

`src/core/automation.py` -- `Automation` class:

| Method | Signature | Description |
|--------|-----------|-------------|
| `click_at` | `(x, y, button="left")` | Click at coordinates |
| `double_click_at` | `(x, y)` | Double-click at coordinates |
| `drag_to` | `(start_x, start_y, end_x, end_y)` | Drag between two points |
| `type_text` | `(text, delay=0.05)` | Type text at cursor |
| `press_key` | `(key)` | Press a single key |
| `send_key_combo` | `(keys: List[str])` | Press key combination |
| `scale_coordinates` | `(x_pct, y_pct, compressed_size)` | Scale compressed image coords to screen |

## Screenshot Module

`src/core/screenshot.py` -- `ScreenCapture` class:

| Method | Returns | Description |
|--------|---------|-------------|
| `take_screenshot(filename, compress)` | `str` (filepath) | Capture and save screenshot |
| `get_base64(filepath)` | `str` | Convert image file to base64 |
| `get_image_info(filepath)` | `dict` | Get image dimensions, format, file size |
| `get_screen_size()` | `Tuple[int, int]` | Get screen resolution |
| `cleanup_old_screenshots(max_age_hours)` | `int` | Remove old screenshots, return count |

## Audio AI Module

`src/core/audio_ai.py`:

- **Whisper**: `transcribe(audio_data)` -- STT with language detection, timestamps, confidence
- **Sesame CSM**: `generate_speech(text)` -- TTS with multi-speaker support, conversation context
- **Conversation Turn**: Full pipeline (transcribe -> respond -> synthesize)

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ZAI_API_KEY` | No* | Z.ai / ZhipuAI API key |
| `ANTHROPIC_API_KEY` | No* | Anthropic Claude API key |
| `OPENAI_API_KEY` | No* | OpenAI API key |
| `OLLAMA_BASE_URL` | No | Custom Ollama URL (default: `http://localhost:11434`) |

*At least one provider must be configured.
