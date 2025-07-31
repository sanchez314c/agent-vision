#!/bin/bash
# AgentVision v0.0.1 - Linux Build Script
# Builds standalone Linux binary using PyInstaller

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo "=== AgentVision Linux Build ==="
echo "Project: $PROJECT_DIR"
echo ""

# Purge existing build artifacts
echo "=== PURGING EXISTING BUILD ARTIFACTS ==="
rm -rf dist/ build/ out/ release/ *.spec 2>/dev/null || true
echo "Build artifacts purged"
echo ""

# Check for virtual environment
if [ -d "venv" ]; then
    echo "=== ACTIVATING VIRTUAL ENVIRONMENT ==="
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo "=== ACTIVATING VIRTUAL ENVIRONMENT ==="
    source .venv/bin/activate
else
    echo "=== CREATING VIRTUAL ENVIRONMENT ==="
    python3 -m venv venv
    source venv/bin/activate
fi

# Install dependencies
echo "=== INSTALLING DEPENDENCIES ==="
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

# Determine entry point (prefer src/app.py)
ENTRY_POINT=""
if [ -f "src/app.py" ]; then
    ENTRY_POINT="src/app.py"
elif [ -f "src/agentvision_main.py" ]; then
    ENTRY_POINT="src/agentvision_main.py"
elif [ -f "RUN_THIS.py" ]; then
    ENTRY_POINT="RUN_THIS.py"
else
    echo "ERROR: No entry point found!"
    exit 1
fi

echo "Entry point: $ENTRY_POINT"
echo ""

# Build Linux binary
echo "=== BUILDING LINUX BINARY ==="
pyinstaller \
    --onefile \
    --name "agentvision" \
    --distpath dist/ \
    --workpath build/ \
    --specpath build/ \
    --add-data "src:src" \
    --add-data "config:config" \
    --hidden-import anthropic \
    --hidden-import openai \
    --hidden-import PIL \
    --hidden-import cv2 \
    --hidden-import numpy \
    --hidden-import pyautogui \
    --hidden-import mss \
    --hidden-import pynput \
    --hidden-import yaml \
    --hidden-import dotenv \
    --hidden-import structlog \
    --hidden-import httpx \
    --hidden-import tenacity \
    --hidden-import click \
    "$ENTRY_POINT"

# Verify build
echo ""
echo "=== BUILD VERIFICATION ==="
if [ -f "dist/agentvision" ]; then
    chmod +x dist/agentvision
    echo "BUILD SUCCESS!"
    echo ""
    ls -la dist/
    echo ""
    echo "Binary: dist/agentvision"
    echo "Size: $(du -h dist/agentvision | cut -f1)"
else
    echo "BUILD FAILED: Binary not found"
    exit 1
fi

echo ""
echo "=== BUILD COMPLETE ==="
