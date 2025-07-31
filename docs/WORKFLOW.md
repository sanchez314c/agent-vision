# Workflow

## Core Automation Loop

AgentVISION follows a simple loop:

1. **User input** -- text from the CLI or voice via Whisper
2. **Screenshot** -- MSS captures the current screen, compresses it, base64-encodes it
3. **AI analysis** -- screenshot + user message sent to the selected AI provider via `chat_with_vision()`
4. **Parse actions** -- AI response is scanned for `[ACTION: ...]` tags
5. **Execute** -- each action (click, type, key, open) is run through the platform automation layer
6. **Repeat** -- back to step 1

## Starting the App

```bash
# Interactive model selection, then enters chat loop
python src/app.py

# Skip selection, go straight to a specific provider and model
python src/app.py --provider ollama --model llava
python src/app.py --provider zhipu --model glm-4.6v
```

## Action Format

The AI responds with natural language plus inline action tags:

```
I can see your desktop. Let me open the browser for you.
[ACTION: open("Firefox")]
```

Multiple actions execute in sequence with a 0.3s delay:

```
I'll type the search query and press Enter.
[ACTION: click(450, 200)]
[ACTION: type("machine learning")]
[ACTION: key("return")]
```

## Voice Workflow

```bash
# Install audio deps first
pip install openai-whisper sounddevice soundfile torch torchaudio

# Continuous listening mode
python src/agentvision_voice.py

# Conversational interface
python src/conversational_agent.py
```

Voice flow: microphone -> Whisper STT -> text command -> standard automation loop.

## Provider Selection

When you run `python src/app.py` without flags, it:

1. Checks which providers have API keys set (or Ollama running)
2. Lists available vision-capable models from each provider
3. Prompts you to pick one
4. Enters the chat loop with that provider and model

Provider priority for `get_default_model()`: Z.ai first, then Ollama.

## Conversation History

The app keeps the last 20 messages in memory. Older messages are dropped to keep the context window manageable. Each message includes the user input and AI response.

## Development Workflow

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint
flake8 src/ tests/

# Type check
mypy src/

# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=xml
```

CI runs all of these on every push to `main` or `develop`, across Python 3.9/3.10/3.11 on three platforms.

## Adding a New Provider

1. Create a class extending `AIProvider` in `src/core/providers.py`
2. Implement `provider_type`, `list_models()`, `chat_with_vision()`
3. Add to `ProviderType` enum
4. Register in `ProviderManager._initialize_providers()`
5. Add the env key to `ProviderManager.ENV_KEYS`

## File Layout

```
src/app.py                  Entry point (recommended)
src/core/providers.py       Provider abstraction
src/core/automation.py      Desktop control
src/core/screenshot.py      Screen capture
src/core/vision_ai.py       Direct Anthropic/OpenAI vision
src/core/audio_ai.py        Whisper + Sesame CSM
src/agents/                 High-level agent implementations
src/tools/                  AI tool-use implementations
src/operate/                OS interaction layer
```
