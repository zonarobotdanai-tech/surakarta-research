# Surakarta Research

- `proposal/`: research proposal (LaTeX, `main.tex` → `main.pdf`)
- `RENCANA_3_MINGGU.md`: the 3-week learning plan
- `tracker/`: **Research Tracker**, a local app to follow the plan, read the papers and translate text

## Research Tracker

The app is plain HTML/CSS/JavaScript served by a small Python server. It runs the same way on **Windows, Linux and macOS**. All you need is **Python 3.8+**, with no extra packages.

### Start it

| OS | How |
|---|---|
| Windows | Double-click `Research Tracker.bat` |
| Linux / macOS | `./start.sh` (or `python3 tracker/app.py`) |

The app opens in a desktop window if `pywebview` is installed. Otherwise it opens in your default browser at `http://127.0.0.1:8765/`.

Options (pass them to `start.sh`, `Research Tracker.bat` or `app.py`):

```
--browser   always open in the default browser
--server    only start the server; open the printed URL yourself
--port N    use another port (default 8765)
```

Stop it by closing the window, or with `Ctrl+C` in the terminal.

### Translating text

Select English text and press **Ctrl+T** in the desktop window, or **Alt+T** in a normal browser (where Ctrl+T opens a new tab).

### Optional: desktop window

```bash
# Windows
pip install pywebview

# Linux (Qt backend)
pip install "pywebview[qt]"
# or the GTK backend on Debian/Ubuntu
sudo apt install python3-gi gir1.2-webkit2-4.1 && pip install pywebview
```

### Your data

Progress, logs and vocabulary are saved in `tracker/data/state.json`, and a daily backup goes to `tracker/data/backups/`. Downloaded papers are stored in `tracker/library/`. To move your progress to another computer, copy `state.json` (or commit it).

Network access happens only when you translate (Google Translate, with MyMemory as fallback), look up a word (dictionaryapi.dev), or download a PDF.
