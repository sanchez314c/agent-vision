#!/bin/bash
# Linux run script for AgentVision

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Check if we're in the right directory
if [ ! -f "$PROJECT_DIR/requirements.txt" ]; then
    echo "❌ Error: requirements.txt not found. Please run from project root."
    exit 1
fi

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Install dependencies if needed
echo "📦 Checking dependencies..."
python3 -c "import anthropic" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing dependencies..."
    pip3 install -r "$PROJECT_DIR/requirements.txt"
fi

echo "🤖 AgentVision - Starting on Linux..."
echo "📍 Project root: $PROJECT_DIR"
echo "🚀 Command: $@"

# Set API key from environment (must be set externally)
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  Warning: ANTHROPIC_API_KEY not set in environment. Some features may not work."
fi

# Handle different commands
case "$1" in
    "install")
        echo "📦 Installing dependencies..."
        pip3 install -r "$PROJECT_DIR/requirements.txt"
        ;;
    "voice")
        echo "🎤 Starting with voice control..."
        cd "$PROJECT_DIR" && python3 src/agentvision_voice.py
        ;;
    "task")
        echo "📋 Starting task orchestrator..."
        cd "$PROJECT_DIR" && python3 src/task_orchestrator.py
        ;;
    *)
        echo "▶️  Starting AgentVision with voice control..."
        cd "$PROJECT_DIR" && python3 src/agentvision_voice.py
        ;;
esac