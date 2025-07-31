# Changelog

## [2026-03-08T16:15] - Ship-Ready Pipeline (Phase 3)

### Fixed
- `pyproject.toml`: Removed stale entry points referencing archived files (`src.agentvision_main:main`, `scripts.agentvision_voice:main`)
- `pyproject.toml`: Updated entry point to canonical `src.app:main`

### Build
- PyInstaller Linux x64 build completed (onedir format, 381MB bundle)
- `--onefile` format exceeded 4GB struct limit due to anthropic/openai package sizes — used `--onedir` instead
- Binary runtime blocked by Python 3.13 libexpat symbol mismatch (PyInstaller toolchain issue, not code)

### Deployed
- Repository pushed to GitHub: https://github.com/sanchez314c/agent-vision
- Staged to `00-GITHUB/ai-tools/agent-vision`

---

## [2026-03-08T15:30] - Forensic Audit & Automatic Remediation (Phase 2)

### Security (CRITICAL)
- Removed hardcoded Anthropic API key from `tests/test_quick_validation.py` and `tests/test_voice_metal.py`
- Archived 17 orphaned Python files containing command injection vulnerabilities to `archive/orphaned-src/`

### Fixed (CRITICAL)
- `scripts/utilities/compile-build-dist.sh`: Fixed PROJECT_ROOT resolving to wrong directory (`scripts/` instead of project root)
- `scripts/utilities/compile-build-dist.sh`: Removed invalid `--target-arch` PyInstaller flag
- `src/operate/models/apis.py`: Fixed unbounded recursive retry in `call_gpt_4o()` and `call_ollama_llava()` (added max_retries=3)

### Fixed (HIGH)
- Created missing `src/core/__init__.py` and `src/agents/__init__.py` (package imports were broken)
- `scripts/run.sh`: Fixed working directory (was running from `scripts/` instead of project root)
- `.github/workflows/ci.yml`: Made `requirements-audio.txt` install conditional (file doesn't exist)

### Archived
- 17 orphaned files moved to `archive/orphaned-src/`: ACTUAL_WORKING_AUTOMATION.py, RUN_THIS.py, agentvision_complete.py, agentvision_main.py, agentvision_voice.py, agentvision_voice_fixed.py, agent_with_recovery.py, conversational_agent.py, multi_step_agent.py, task_orchestrator.py, terminal_spectacle.py, voice_input.py, voice_input_simple.py, working_automation.py, core/coordinate_fix.py, core/simple_vision.py, core/working_automation.py

### Notes
- Full audit report written to AUDIT_REPORT.md (45 script findings, 52 Python findings)
- Test suite remains non-functional (0 pytest-discoverable tests) — requires full rewrite, deferred
- compile-build-dist.sh PYINSTALLER_OPTS word-splitting issue noted but deferred (requires array refactor)

---

## [2026-03-08T15:10] - Repository Compliance Audit (Phase 1)

### Fixed
- .gitignore: Added missing patterns (*.pyc, .venv/, coverage/, .cache/, .pytest_cache/, .mypy_cache/, IDE files)
- AGENTS.md: Synced with CLAUDE.md (was out of sync)

### Compliance
- All 27 standard documentation files present
- All 3 run-source scripts present and executable
- All required directories exist (archive/, docs/, resources/icons/, tests/)
- All .gitignore patterns complete
- Python version pinned (.python-version: 3.11)
- Metadata correct (author, repository, license)
- No version folders, stray files, or OS junk detected

---

## [2026-03-08T15:00] - Documentation Standardization & Security Remediation

### Security
- **CRITICAL**: Removed hardcoded Anthropic API key from `scripts/run-source-linux.sh`, `scripts/run-source-macos.sh`, `scripts/run-source-windows.bat` (6 locations total)
- All three scripts now read `ANTHROPIC_API_KEY` from environment with a warning if unset

### Fixed
- `run-source-windows.bat` (root): Changed entry point from `python RUN_THIS.py` to `python src\app.py`
- `scripts/build-linux.sh`: Reordered entry point detection to prefer `src/app.py` first
- `CLAUDE.md`: Fixed compile script path to `./scripts/utilities/compile-build-dist.sh`
- CHANGELOG.md: Fixed date inconsistency (v1.0.1 was dated 2025-02-07, corrected to 2026-02-07)
- VERSION_MAP.md: Fixed matching date inconsistency
- Removed fictional "Unreleased" section with aspirational features that never existed

### Changed
- docs/INSTALLATION.md: Replaced hedge about nonexistent `requirements-audio.txt` with correct `poetry install --with audio`
- docs/API.md: Added note that Anthropic/OpenAI are accessed via VisionAI class, not ProviderManager
- CONTRIBUTING.md: Updated AI Integration section to list all four supported providers

### Archived (moved to archive/dev-stale-docs/)
- dev/ENHANCEMENT_SUMMARY.md (obsolete directory references)
- dev/LEARNINGS.md (AI-generated filler with fabricated metrics)
- dev/MASTER-PRD.md (aspirational marketing fiction)
- dev/prd.md (redundant with docs/PRD.md)
- dev/VERSION_MAP.md (redundant with root, inconsistent dates)
- dev/PORTFOLIO_STATUS.md (stale arbitrary scores)

---

## [2026-03-07T23:30] - Full Documentation Standardization (27/27)

### Created
- VERSION_MAP.md at project root (version history with key files per release)
- docs/API.md (provider interface, action format, module APIs, environment variables)
- docs/BUILD_COMPILE.md (PyInstaller builds, CI pipeline, platform scripts)
- docs/DEPLOYMENT.md (installation options, environment setup, platform requirements)
- docs/FAQ.md (common questions about setup, providers, voice, troubleshooting)
- docs/TROUBLESHOOTING.md (provider, screenshot, automation, voice, and dependency issues)
- docs/TECHSTACK.md (all packages, tools, platform dependencies with versions)
- docs/WORKFLOW.md (core automation loop, voice workflow, dev workflow, adding providers)
- docs/QUICK_START.md (5-minute getting started guide)
- docs/LEARNINGS.md (technical discoveries from development)
- docs/PRD.md (product requirements, features, architecture, success criteria)
- docs/TODO.md (prioritized roadmap with done/pending items)

### Changed
- docs/README.md rewritten as full documentation index linking all 15 docs/ files

### Standard Files Checklist (27/27)
- ROOT (9): README.md, CHANGELOG.md, CONTRIBUTING.md, LICENSE, CODE_OF_CONDUCT.md, SECURITY.md, CLAUDE.md, AGENTS.md, VERSION_MAP.md
- GITHUB (3): .github/ISSUE_TEMPLATE/bug_report.md, .github/ISSUE_TEMPLATE/feature_request.md, .github/PULL_REQUEST_TEMPLATE.md
- DOCS (15): docs/README.md, docs/ARCHITECTURE.md, docs/INSTALLATION.md, docs/DEVELOPMENT.md, docs/API.md, docs/BUILD_COMPILE.md, docs/DEPLOYMENT.md, docs/FAQ.md, docs/TROUBLESHOOTING.md, docs/TECHSTACK.md, docs/WORKFLOW.md, docs/QUICK_START.md, docs/LEARNINGS.md, docs/PRD.md, docs/TODO.md

---

## [2026-03-07T22:40] - Documentation Audit & Corrections

### Security
- **CRITICAL**: Removed hardcoded Anthropic API key from `src/agentvision_voice_fixed.py:237` — key should be rotated immediately

### Fixed
- Removed fabricated metrics, fake contributor stats, and marketing fluff from CHANGELOG.md
- Fixed CONTRIBUTING.md: `./RUN.sh` reference changed to `python src/app.py`, removed nonexistent `requirements-audio.txt` reference
- Fixed CODE_OF_CONDUCT.md: updated attribution from v2.0 to v2.1
- Fixed SECURITY.md: removed nonexistent env vars (`DISABLE_AUDIO`, `DISABLE_FILE_OPERATIONS`), added `ZAI_API_KEY`
- Fixed .env.example: added `ZAI_API_KEY` and `OLLAMA_BASE_URL` (primary provider keys)
- Fixed CLAUDE.md: corrected `./run.sh` references to `python src/app.py` and `./run-source-linux.sh`
- Fixed config/project.yml: changed language from `typescript` to `python`
- Fixed run-source-linux.sh and run-source-mac.sh: now launch `src/app.py` instead of legacy `RUN_THIS.py`
- Fixed bug_report.md: updated version example from 0.1.1 to 1.0.0
- Fixed docs/INSTALLATION.md: corrected build script path
- Fixed README.md: version badge updated from 1.0.0 to 1.0.1
- Rewrote tests/README.md to reflect actual test files and structure

### Moved
- VERSION_MAP.md from root to dev/ (internal doc)

---

## [2026-03-07] - Documentation Standardization

### Added
- Created CODE_OF_CONDUCT.md (Contributor Covenant v2.0)
- Created docs/ARCHITECTURE.md with full system architecture from source code analysis
- Created docs/INSTALLATION.md with prerequisites, quick start, provider setup, and troubleshooting
- Created docs/DEVELOPMENT.md merging tech stack, build, and workflow documentation

### Changed
- Moved SECURITY.md from docs/ to project root (standard location)
- Moved .github/PULL_REQUEST_TEMPLATE/default.md to .github/PULL_REQUEST_TEMPLATE.md (standard location)
- Moved docs/TODO.md to dev/TODO.md (internal doc)
- Moved docs/PORTFOLIO_STATUS.md to dev/PORTFOLIO_STATUS.md (internal doc)
- Merged docs/tech-stack.md content into docs/DEVELOPMENT.md
- Updated LICENSE copyright to 2026 Jason Paul Michaels
- Rewrote README.md to reflect actual multi-provider architecture and current codebase
- Archived docs/tech-stack.md and docs/DOCUMENTATION_INDEX.md (content merged)

### Standard Files Status
- ROOT: README.md, CHANGELOG.md, CONTRIBUTING.md, LICENSE, CODE_OF_CONDUCT.md, SECURITY.md, CLAUDE.md, AGENTS.md
- GITHUB: .github/ISSUE_TEMPLATE/bug_report.md, .github/ISSUE_TEMPLATE/feature_request.md, .github/PULL_REQUEST_TEMPLATE.md
- DOCS: docs/ARCHITECTURE.md, docs/INSTALLATION.md, docs/DEVELOPMENT.md

---

## [2026-02-07 22:02:52] - Repository Compliance Fixes

### Added
- Created CLAUDE.md from AGENTS.md for consistency
- Added .gitkeep to protected empty folders (archive/, docs/, resources/, tests/, config/, logs/)
- Created resources/icons/ with placeholder icon where missing
- Created missing package.json for multiplicity

### Fixed  
- Renamed build_resources/ to resources/ (standard naming)
- Removed OS junk files (.DS_Store, Thumbs.db, ._*, Desktop.ini)
- Removed runtime artifacts (.pid files, logs) from presence-ai
- Added *.pid to .gitignore in presence-ai

### Structure
- All protected folders now have .gitkeep to prevent deletion
- Standard resources/ structure enforced
- Documentation synced (CLAUDE.md created where missing)

---

## [1.0.1] - 2026-02-07

### Fixed
- Repository compliance: Created `.editorconfig` for code formatting consistency
- Repository compliance: Added `resources/icons/` directory with `.gitkeep`
- Repository compliance: Updated `.gitignore` with `archive/` and OS junk patterns
- Repository compliance: Updated LICENSE copyright to J. Michaels (sanchez314c)
- Repository compliance: Updated `pyproject.toml` authors and repository URL
- Repository compliance: Added `docs/DOCUMENTATION_INDEX.md`
- Repository compliance: Added `.gitkeep` to `dist/` and `docs/` directories

### Changed
- Version bump: `pyproject.toml` version updated from 0.0.1 to 1.0.0

---

## [1.0.0] - 2025-08-30

### Added
- Multi-provider AI desktop automation (Z.ai GLM, Ollama, Anthropic, OpenAI)
- Voice command support via OpenAI Whisper (local processing)
- Cross-platform desktop control (macOS, Windows, Linux)
- Screenshot capture with MSS + LANCZOS compression
- Action tag parsing: `[ACTION: click(x, y)]`, `[ACTION: type("text")]`, etc.
- Provider abstraction layer with unified `chat_with_vision()` interface
- Interactive model selection at startup
- CLI flags: `--provider`, `--model`, `--list`, `--status`
- Platform-native automation backends (AppleScript, xdotool, PowerShell) with PyAutoGUI fallback
- Async architecture throughout
- Coordinate scaling for compressed screenshot analysis
- Structured logging with structlog

---

## [0.0.1] - 2025-08-15

### Added
- Initial project structure and proof of concept
- Basic voice input and screen capture
- PyAutoGUI automation framework