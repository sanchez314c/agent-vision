# Product Requirements Document: AgentVISION

**Version**: 1.0
**Status**: Production Ready

## Problem

Desktop automation today requires scripting (AppleScript, AutoHotKey, PowerShell) or coordinate-based macro tools that break when the UI changes. Non-technical users can't automate repetitive tasks, and even developers spend time maintaining brittle scripts.

## Solution

AgentVISION uses AI vision models to understand what's on screen and execute actions through natural language commands. You say what you want done, the AI figures out how.

**How it works:**
1. User types or speaks a command
2. System captures a screenshot
3. Screenshot + command go to a vision-capable AI model
4. AI responds with action tags (`[ACTION: click(x, y)]`, etc.)
5. System executes those actions via platform-native tools

## Target Users

1. **Productivity workers** -- people doing repetitive desktop tasks (email, data entry, app switching)
2. **Accessibility users** -- people with mobility limitations who need hands-free computer control
3. **Developers** -- quick automation without writing scripts

## Core Features

### Multi-Provider AI Vision (Implemented)
- Z.ai GLM-4.6V, Ollama (local LLaVA), Anthropic Claude, OpenAI GPT-4V
- Unified interface via `AIProvider` ABC and `ProviderManager`
- Interactive model selection at startup
- CLI flags for direct provider/model specification

### Desktop Automation (Implemented)
- Click, type, key press, open app
- Platform-native backends: AppleScript (macOS), xdotool (Linux), PowerShell (Windows)
- PyAutoGUI/pynput fallback
- Coordinate scaling for high-DPI screens
- Drag support

### Voice Control (Implemented)
- OpenAI Whisper for local speech-to-text
- Continuous listening mode (`agentvision_voice.py`)
- Conversational interface (`conversational_agent.py`)
- Sesame AI CSM for speech generation (experimental)

### Screenshot Pipeline (Implemented)
- MSS-based capture across all platforms
- LANCZOS compression to keep API payload small
- JPEG quality and max pixel controls
- Base64 encoding for API transmission

## Non-Functional Requirements

| Requirement | Target | Current |
|-------------|--------|---------|
| Voice recognition accuracy | 95%+ | ~95% (Whisper) |
| Response time (voice to action) | < 2s | ~2s |
| Task completion rate | 90%+ | ~90% |
| Supported platforms | 3 | 3 (macOS, Windows, Linux) |

## Architecture

```
Provider Layer:   Z.ai (GLM) | Ollama | Anthropic | OpenAI
Input Layer:      Voice (Whisper) | Text CLI
Vision Layer:     Screenshot Capture -> AI Analysis -> Action Planning
Automation Layer: Platform-native tools -> PyAutoGUI fallback
Platform Layer:   macOS | Windows | Linux
```

Key files:
- `src/app.py` -- main entry point, chat loop, action parsing
- `src/core/providers.py` -- provider abstraction
- `src/core/automation.py` -- cross-platform desktop control
- `src/core/screenshot.py` -- screen capture with compression
- `src/core/audio_ai.py` -- Whisper + Sesame CSM

## Future Enhancements

- Advanced command learning (adapt to user habits)
- Custom voice command workflows
- Local AI model improvements (reduce API dependency)
- Plugin architecture for app-specific integrations
- Mobile companion app for remote voice control
- Smart safety checks (detect and confirm destructive operations)

## Success Criteria

- User can control their desktop through natural language without writing any code
- System adapts to UI changes (not hardcoded coordinates)
- Works across macOS, Windows, and Linux with the same command set
- Voice commands work in normal office environments (Whisper handles background noise)
