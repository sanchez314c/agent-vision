# TODO

## High Priority

- [ ] **Response time optimization** -- target sub-1.5s voice-to-action (currently ~2s). Screen analysis caching and command prediction.
- [ ] **Error recovery** -- automatic retry with alternative approaches when actions fail (UI changes, network issues, temporary system load).
- [ ] **Windows platform optimization** -- native Win32 API integration instead of relying on PyAutoGUI for everything.

## Medium Priority

- [ ] **Advanced command learning** -- adaptive command interpretation based on usage patterns.
- [ ] **Custom voice commands** -- user-defined automation sequences (e.g., "Start work mode" opens specific apps).
- [ ] **Smart safety checks** -- AI-powered detection of potentially harmful commands, require confirmation for destructive operations.
- [ ] **Advanced screen context** -- better handling of multi-monitor setups and complex application interfaces.
- [ ] **Type annotations** -- complete type hint coverage across the codebase (currently ~80%).
- [ ] **Test coverage** -- increase from basic unit tests to 90%+ coverage including integration tests.

## Low Priority / Future

- [ ] **Local AI models** -- reduce dependency on external APIs, investigate local vision models beyond Ollama.
- [ ] **Plugin architecture** -- modular command extensions for app-specific integrations.
- [ ] **Mobile companion app** -- remote voice control from smartphone.
- [ ] **Predictive automation** -- suggest actions based on current context and usage patterns.
- [ ] **Third-party app APIs** -- direct API integration (Slack, Gmail, etc.) instead of UI automation for supported apps.
- [ ] **Audit trail** -- optional logging of all executed commands for security review.
- [ ] **Gesture + voice commands** -- combine hand gestures with voice for complex commands (research phase).

## Done

- [x] Multi-provider AI support (Z.ai, Ollama, Anthropic, OpenAI)
- [x] Cross-platform automation (macOS, Windows, Linux)
- [x] Voice command support via Whisper
- [x] Screenshot capture with MSS + LANCZOS compression
- [x] Action tag parsing and execution
- [x] Interactive model selection
- [x] CLI flags (--provider, --model, --list, --status)
- [x] Coordinate scaling for high-DPI screens
- [x] Structured logging with structlog
- [x] CI pipeline (GitHub Actions) with test/build/security jobs
