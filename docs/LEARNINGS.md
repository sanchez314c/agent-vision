# Learnings

Key technical discoveries and lessons learned during AgentVISION development.

## AI Service Integration

Combining multiple AI services (Whisper STT + Claude/GPT-4V vision + desktop automation) requires careful orchestration. The three-layer architecture (input -> analysis -> action) with clear separation made error handling manageable. Each layer can fail independently without crashing the whole pipeline.

Fallback paths matter: if the primary provider fails, the system tries the next available one. This is why the `ProviderManager` checks all configured providers on startup.

## Cross-Platform Automation

PyAutoGUI provides a solid cross-platform foundation, but platform-native tools are faster and more reliable:
- **macOS**: AppleScript (`osascript`) for clicks and keystrokes, `cliclick` for precise mouse control
- **Linux**: `xdotool` for everything, `xte` as secondary fallback
- **Windows**: PowerShell `SendKeys` and `mouse_event` via Win32 API interop

The automation system tries native tools first and falls back to PyAutoGUI/pynput. Do not collapse this into PyAutoGUI-only -- the native tools handle edge cases (special characters, modifier keys, high-DPI screens) that PyAutoGUI struggles with.

## Coordinate Scaling

When the AI sees a compressed screenshot (e.g. 960x540) but the actual screen is 1920x1080, pixel coordinates from the AI response need scaling. The `scale_coordinates()` method in `src/core/automation.py` handles this. Without it, clicks land in the wrong spot on high-DPI displays.

## Voice Interface Design

Users expect immediate feedback when they speak a command. Adding a "Working..." acknowledgment before the AI finishes processing made the system feel much more responsive, even though actual latency didn't change.

Whisper model loading is slow (10-15 seconds on first call). Pre-loading the model at startup hides this from the user.

## Screenshot Optimization

Sending full-resolution screenshots to vision APIs is wasteful. LANCZOS resampling down to ~768K pixels preserves enough detail for the AI to identify UI elements while keeping API costs and latency down. JPEG quality of 70-75 is the sweet spot.

## API Cost Management

Screen analysis on every interaction gets expensive fast. Three strategies that helped:
1. **Caching**: Don't re-analyze if the screen hasn't changed (hash-based change detection)
2. **Compression**: Smaller images = fewer tokens = lower cost
3. **Conversation history**: Keep context so the AI doesn't need to re-analyze elements it's already seen

## Action Tag Parsing

The `[ACTION: click(x, y)]` format is simple enough that the AI reliably produces it across different providers (Claude, GPT-4V, GLM, LLaVA). More complex formats (JSON actions, function calls) caused inconsistency across providers. Keep the action format simple and parse it with regex.

## Error Handling Patterns

Desktop automation is inherently fragile. The key patterns:
- Always verify screen state before acting (take a screenshot first)
- Add delays between actions (0.3s default, configurable)
- Catch and log errors per-action so one failed click doesn't abort the whole sequence
- Keep conversation history so the AI can try again with context about what went wrong

## Testing

External APIs must be mocked in unit tests -- the CI pipeline can't call live AI services. `pytest-asyncio` with `asyncio_mode = "auto"` handles the async test patterns throughout the codebase.

## Operate Module Independence

The `src/operate/` module is a separate OS interaction layer with its own config, exceptions, and utilities. It does not depend on `src/core/`. This separation exists because `operate/` handles lower-level OS concerns (OCR, label detection, OS-specific behavior) while `core/` handles the AI and automation logic.
