#!/bin/bash
# Logo3D — start the backend server

set -e
cd "$(dirname "$0")/backend"

# Check Python
python3 --version || { echo "Python 3 required"; exit 1; }

# Install deps if needed
if ! python3 -c "import fastapi" 2>/dev/null; then
  echo "Installing dependencies..."
  pip3 install -r requirements.txt
fi

# Blender path (override with env var if needed)
export BLENDER_BIN="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"

echo ""
echo "╔═══════════════════════════════════════════╗"
echo "║     Logo3D — AI 3D Logo Generator         ║"
echo "╠═══════════════════════════════════════════╣"
echo "║  Frontend:  http://localhost:8000          ║"
echo "║  API docs:  http://localhost:8000/docs     ║"
echo "║  Blender:   $BLENDER_BIN"
echo "╚═══════════════════════════════════════════╝"
echo ""

python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
