# Troubleshooting

## Provider Issues

### No Models Available

**Symptom**: `python src/app.py --list` shows nothing.

**Fix**: Configure at least one provider:
```bash
# Option A: Set an API key
export ZAI_API_KEY='your-key'
export ANTHROPIC_API_KEY='your-key'
export OPENAI_API_KEY='your-key'

# Option B: Start Ollama locally
ollama serve
ollama pull llava
```

### Z.ai API Errors

**Symptom**: `Z.ai API error (401)` or `(403)`.

**Fix**: Check that `ZAI_API_KEY` is set correctly. The key is for the Coding API at `api.z.ai`, not the General API.

### Ollama Connection Refused

**Symptom**: Ollama provider shows as unavailable.

**Fix**: Make sure Ollama is running (`ollama serve`). If it's on a different machine, set `OLLAMA_BASE_URL`:
```bash
export OLLAMA_BASE_URL='http://192.168.1.100:11434'
```

## Screenshot Issues

### Capture Fails on Linux

**Symptom**: `RuntimeError: Screenshot capture failed` or blank screenshots.

**Fixes**:
- Install screenshot tools: `sudo apt install xdotool scrot gnome-screenshot`
- Make sure X11 is running (check with `echo $DISPLAY`)
- On Wayland, install XWayland or use `gnome-screenshot` as the capture method

### Capture Fails on macOS

**Symptom**: Screenshots are blank or permission errors.

**Fix**: Grant permissions in System Preferences > Privacy & Security:
- Accessibility (for input simulation)
- Screen Recording (for screenshots)

After granting, restart the terminal.

### Images Too Large for API

**Symptom**: API rejects the image or responses are slow.

**Fix**: Reduce screenshot size in `.env`:
```bash
SCREENSHOT_QUALITY=60
SCREENSHOT_MAX_PIXELS=768000
```

Or in `config/development/vision_config.yaml`:
```yaml
screenshot:
  quality: 60
  max_pixels: 768000
```

## Automation Issues

### Clicks Land in Wrong Position

**Symptom**: The AI identifies the right element but clicks somewhere else.

**Causes**:
1. **High-DPI scaling**: The AI sees a compressed image but the screen is higher res. The coordinate scaling system in `src/core/automation.py` handles this, but it depends on `pyautogui.size()` returning the correct resolution.
2. **Multi-monitor**: The screenshot might capture all monitors but the coordinates are relative to one.

**Fix**: Check your screen size detection:
```python
import pyautogui
print(pyautogui.size())  # Should match your actual screen resolution
```

### PyAutoGUI Not Working on Linux

**Symptom**: `ModuleNotFoundError: No module named 'tkinter'` or mouse/keyboard not responding.

**Fix**:
```bash
sudo apt install python3-tk python3-dev xdotool
```

### Automation Blocked on macOS

**Symptom**: `AppleScript click failed` or similar errors.

**Fix**: Go to System Preferences > Privacy & Security > Accessibility and add your terminal (Terminal.app, iTerm2, etc.) to the allowed list.

## Voice Issues

### Whisper Model Loading Slow

**Symptom**: 10-15 second delay on first voice command.

**Explanation**: Normal. Whisper loads the model into memory on first use. Subsequent transcriptions are fast.

**Mitigation**: Use a smaller model (`tiny` or `base`) via `WHISPER_MODEL=tiny` in `.env`.

### No Audio Input Detected

**Symptom**: Voice mode starts but doesn't hear anything.

**Fixes**:
- Check your microphone is connected and selected as default input
- On Linux: `sudo apt install portaudio19-dev` then `pip install sounddevice`
- On macOS: Grant microphone permissions in System Preferences

### Whisper Transcription Errors

**Symptom**: Recognized text doesn't match what you said.

**Fixes**:
- Use a larger model (`base` or `small` instead of `tiny`)
- Reduce background noise
- Speak clearly and at normal pace
- Set the language explicitly: `WHISPER_LANGUAGE=en`

## Dependency Issues

### Import Errors

**Symptom**: `ModuleNotFoundError` for any package.

**Fix**: Reinstall all dependencies:
```bash
pip install -r requirements.txt
```

For voice features:
```bash
pip install openai-whisper sounddevice soundfile torch torchaudio
```

### Conflicting Package Versions

**Symptom**: Weird errors after upgrading a package.

**Fix**: Create a fresh virtual environment:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Performance Issues

### High API Costs

**Symptom**: Provider bills are higher than expected.

**Mitigation**:
- Use Ollama for local processing (free, no API calls)
- Reduce screenshot quality to send smaller images
- The app keeps conversation history to 20 messages max; older messages are dropped

### High Memory Usage

**Symptom**: Python process uses a lot of RAM.

**Causes**: Whisper models (especially `large`) load entirely into memory. PyTorch itself uses significant memory.

**Fix**: Use a smaller Whisper model or skip voice features entirely.

## General

### Check System Status

```bash
# See which providers are available
python src/app.py --status

# List all models
python src/app.py --list
```

### Enable Debug Logging

Set in `.env`:
```bash
LOG_LEVEL=DEBUG
DEBUG=true
```

Or in `config/development/vision_config.yaml`:
```yaml
logging:
  level: "DEBUG"
```
