# Version Map - AgentVISION

## Active Version

| Version | Location | Status | Notes |
|---------|----------|--------|-------|
| **1.0.1** | `/` (root) | ACTIVE | Production-ready multi-provider desktop automation |

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 1.0.1 | 2026-02-07 | Repository compliance fixes, .editorconfig, pyproject.toml updates |
| 1.0.0 | 2025-08-30 | Multi-provider AI desktop automation (Z.ai GLM, Ollama, Anthropic, OpenAI), voice commands via Whisper, cross-platform automation |
| 0.0.1 | 2025-08-15 | Initial project structure and proof of concept |

## Key Files Per Version

### v1.0.1 (current)

| File | Purpose |
|------|---------|
| `src/app.py` | Main entry point with provider selection and chat loop |
| `src/core/providers.py` | Provider abstraction (`AIProvider`, `ProviderManager`, `OllamaProvider`, `ZhipuProvider`) |
| `src/core/automation.py` | Cross-platform click/type/key with platform-native + PyAutoGUI fallback |
| `src/core/screenshot.py` | MSS-based capture with LANCZOS compression |
| `src/core/vision_ai.py` | Vision analysis using Anthropic/OpenAI directly |
| `src/core/audio_ai.py` | Whisper STT + Sesame CSM speech generation |
| `pyproject.toml` | Project metadata, tool config (black, isort, mypy, pytest) |

---

*Last Updated: 2026-03-07*
