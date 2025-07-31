# Frequently Asked Questions

## General

**What is AgentVISION?**

A multi-provider AI desktop automation system. It captures your screen, sends the screenshot to a vision-capable AI model, and executes whatever actions the AI decides on -- clicking, typing, pressing keys, opening apps. You tell it what to do in plain text (or voice), and it figures out how.

**Which AI providers are supported?**

Z.ai (GLM-4.6V for vision), Ollama (any local model like LLaVA), Anthropic (Claude), and OpenAI (GPT-4V). You only need one configured to use the app.

**Does it work offline?**

Only with Ollama running locally. All other providers require internet access for API calls. Voice recognition with Whisper runs locally regardless.

**What platforms are supported?**

macOS, Windows, and Linux. Each platform has native automation backends (AppleScript, PowerShell, xdotool) with PyAutoGUI as the universal fallback.

## Setup

**How do I get started?**

```bash
pip install -r requirements.txt
export ZAI_API_KEY='your-key'   # or any other provider key
python src/app.py
```

See [Installation](INSTALLATION.md) for full details.

**Do I need all the API keys?**

No. You need at least one provider configured. Ollama needs no key at all -- just have it running.

**How do I use Ollama with AgentVISION?**

Install Ollama, pull a vision-capable model (`ollama pull llava`), start it (`ollama serve`), then run `python src/app.py --provider ollama --model llava`.

**What Python version do I need?**

Python 3.9 or higher. Tested on 3.9, 3.10, and 3.11.

## Voice Control

**How do I enable voice commands?**

Install the audio dependencies: `pip install openai-whisper sounddevice soundfile torch torchaudio`. Then run `python src/agentvision_voice.py` for continuous listening or `python src/conversational_agent.py` for a conversational interface.

**Which Whisper model should I use?**

- `tiny` -- fastest, lowest accuracy, good for quick tests
- `base` -- good balance for English
- `small`/`medium` -- better accuracy, slower
- `large` -- best accuracy, needs lots of RAM and a GPU helps

Set via `WHISPER_MODEL` env var or `config/development/vision_config.yaml`.

## Troubleshooting

**"No models available"**

No providers are configured. Set at least one API key (`ZAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) or start Ollama locally.

**Screenshot capture fails on Linux**

Install `xdotool` (`sudo apt install xdotool`) and make sure X11 is running. On Wayland, you need XWayland or `gnome-screenshot`.

**Permission denied on macOS**

Grant Accessibility and Screen Recording permissions in System Preferences > Privacy & Security. The app needs these to capture your screen and simulate input.

**PyAutoGUI import errors on Linux**

Install Tkinter and dev headers: `sudo apt install python3-tk python3-dev`.

**Clicks land in the wrong place**

This usually happens with high-DPI screens. The AI sees a compressed image but the actual screen is higher resolution. The coordinate scaling system in `src/core/automation.py` handles this, but if it's still off, check that `pyautogui.size()` reports the correct screen resolution.

**Voice recognition is slow**

The first call loads the Whisper model into memory (10-15 seconds). After that it should be fast. Use a smaller model (`tiny` or `base`) if latency is a problem. GPU acceleration (CUDA) helps significantly for larger models.

See [Troubleshooting](TROUBLESHOOTING.md) for more.
