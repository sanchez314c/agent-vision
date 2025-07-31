#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Running Agent Vision from source (macOS) ==="

[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate
[ -f "requirements.txt" ] && pip install -r requirements.txt -q
python src/app.py "$@"
