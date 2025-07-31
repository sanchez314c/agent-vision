# Quick Start

## 1. Install Dependencies

```bash
git clone https://github.com/sanchez314c/agent-vision.git
cd agent-vision
pip install -r requirements.txt
```

## 2. Configure a Provider

Pick at least one:

```bash
# Z.ai GLM models (vision-capable)
export ZAI_API_KEY='your-key'

# Anthropic Claude
export ANTHROPIC_API_KEY='your-key'

# OpenAI GPT-4V
export OPENAI_API_KEY='your-key'

# Or just run Ollama locally (no key needed)
ollama pull llava && ollama serve
```

## 3. Run It

```bash
python src/app.py
```

This launches interactive model selection, then drops you into a chat. Tell the AI what to do and it controls your desktop.

## 4. Direct Launch (Skip Selection)

```bash
python src/app.py --provider ollama --model llava
python src/app.py --provider zhipu --model glm-4.6v
```

## 5. Check Available Models

```bash
python src/app.py --list     # List all vision models
python src/app.py --status   # Show provider status
```

## 6. Voice Control (Optional)

```bash
pip install openai-whisper sounddevice soundfile torch torchaudio
python src/agentvision_voice.py
```

## What Happens

1. You type (or speak) a command
2. AgentVISION takes a screenshot of your desktop
3. The screenshot + your command go to the AI model
4. The AI analyzes what's on screen and responds with actions
5. AgentVISION executes those actions (clicks, typing, key presses)
6. Repeat

## Example Session

```
You: Open Firefox and go to github.com
  Taking screenshot...
  Thinking (GLM 4.6V)...
  Executing 3 action(s):
  -> Opening: Firefox
  -> Clicking at (450, 65)
  -> Typing: github.com