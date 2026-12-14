#!/usr/bin/env bash
# Open the Research Tracker server control panel (Start/Stop buttons, phone access).
cd "$(dirname "$0")/tracker" || exit 1
PY=$(command -v python3 || command -v python) || { echo "Python 3 is not installed: sudo apt install python3 python3-tk" >&2; exit 1; }
if ! "$PY" -c "import tkinter" 2>/dev/null; then
  echo "Tkinter is missing. Install it with: sudo apt install python3-tk" >&2
  exit 1
fi
exec "$PY" control.py "$@"
