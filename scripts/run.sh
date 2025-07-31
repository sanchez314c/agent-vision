#!/bin/bash
# AgentVISION - Multi-Provider AI Desktop Automation
#
# Usage:
#   ./run.sh              # Interactive model selection
#   ./run.sh --list       # List all available models
#   ./run.sh --status     # Show provider status

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not found."
    exit 1
fi

# Run the app
cd "$SCRIPT_DIR/.."
python3 src/app.py "$@"
