# Build & Compile

## Building from Source

AgentVISION is a Python project. No compilation is needed for development -- just run `python src/app.py` directly.

For distributing standalone executables, PyInstaller packages the app into a single binary per platform.

## Prerequisites

- Python 3.9+
- pip
- PyInstaller 6.0+ (dev dependency)

## Quick Build

```bash
# Install build dependencies
pip install -r requirements.txt
pip install pyinstaller

# Build standalone executable
./scripts/utilities/compile-build-dist.sh --quick
```

The compiled binary lands in `dist/`.

## Build Scripts

| Script | Platform | Description |
|--------|----------|-------------|
| `scripts/utilities/compile-build-dist.sh` | Linux/macOS | PyInstaller build with `--quick` flag for single-platform |
| `scripts/build-linux.sh` | Linux | Linux-specific build script |
| `run-source-linux.sh` | Linux | Run from source (no build needed) |
| `run-source-mac.sh` | macOS | Run from source (no build needed) |
| `run-source-windows.bat` | Windows | Run from source (no build needed) |

## CI/CD Build Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) builds executables automatically:

1. **Test job** runs first: formatting (black, isort), linting (flake8), type checking (mypy), and tests (pytest) across Python 3.9/3.10/3.11 on Ubuntu, Windows, macOS.
2. **Build job** runs after tests pass: builds standalone binaries per platform using PyInstaller.
3. **Security job** runs `safety` (dependency audit) and `bandit` (code scan).

Build artifacts are uploaded as GitHub Actions artifacts with 7-day retention.

## Running from Source

The preferred development workflow is running directly from source:

```bash
# Linux
./run-source-linux.sh

# macOS
./run-source-mac.sh

# Windows
run-source-windows.bat

# Or directly
python src/app.py
```

## Platform Notes

**Linux**: Requires `xdotool` for automation. Install with `sudo apt install xdotool`.

**macOS**: Needs Accessibility and Screen Recording permissions in System Preferences. Optional: `brew install cliclick` for precise mouse control.

**Windows**: PowerShell 5.1+ (included with Windows 10/11). No extra system deps.

## Model Weights

The file `src/operate/models/weights/best.pt` contains pre-trained detection model weights. This file is included in the build and should not be regenerated or removed.
