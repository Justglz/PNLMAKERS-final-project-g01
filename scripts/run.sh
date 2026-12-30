#!/usr/bin/env bash
# Install the project if needed, then start the dashboard.
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v python3.12 > /dev/null; then
    echo "Error: python3.12 is not installed. Try: sudo apt install python3.12" >&2
    exit 1
fi

if ! python3.12 -c "import venv, ensurepip" 2> /dev/null; then
    echo "Error: venv is missing. Try: sudo apt install python3.12-venv" >&2
    exit 1
fi

if [ ! -x .venv/bin/pip ]; then
    python3.12 -m venv .venv
fi
.venv/bin/python -m pip install --quiet -r requirements.txt

# Load the local settings if the file exists.
if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

echo "Dashboard: http://127.0.0.1:8050"
exec .venv/bin/python -m gunicorn --bind 127.0.0.1:8050 --workers 2 src.app.main:server
