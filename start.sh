#!/usr/bin/env bash
# Start the Research Tracker on Linux or macOS.
#   ./start.sh            desktop window if pywebview is installed, otherwise the browser
#   ./start.sh --browser  always open in the default browser
#   ./start.sh --server   only start the server (no window, no browser)
#   ./start.sh --lan      also open it from a phone on the same Wi-Fi
cd "$(dirname "$0")/tracker" || exit 1

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "Python 3 is not installed. Install it first, e.g.: sudo apt install python3" >&2
  exit 1
fi

exec "$PY" app.py "$@"
