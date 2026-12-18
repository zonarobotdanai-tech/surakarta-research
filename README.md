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
--lan       also allow a phone on the same Wi-Fi (see below)
```

Stop it by closing the window, or with `Ctrl+C` in the terminal.

### Server control panel (buttons)

| OS | How |
|---|---|
| Windows | Double-click `Research Tracker Server.bat` |
| Linux / macOS | `./server.sh` (needs Tkinter: `sudo apt install python3-tk`) |

A small window with **Start** / **Stop**, the **port**, an **Allow phone access** switch, **Open on this PC**, and the address to open on your phone with a **Copy** button. Closing the window stops the server.

### Open it on your phone

Easiest: open the control panel, tick **Allow phone access**, press **Start**, and open the address it shows. Without the panel, start with `--lan` (`./start.sh --lan`, or `"Research Tracker.bat" --lan` on Windows); the terminal prints an address such as:

```
http://192.168.1.20:8765/?key=AbCd...
```

Open that address in the phone's browser. The phone has to be on the same Wi-Fi as the computer. The phone remembers the key, so afterwards `http://192.168.1.20:8765/` is enough.

- The key is stored in `tracker/data/lan_key.txt` (never committed). To sign out every phone, press **New key** in the control panel (or delete that file).
- Keep the address private: anyone with it on the same network can change your data. Without the key, other devices get no access.
- If the phone cannot connect, allow the port in the firewall: Windows asks the first time (allow it for *Private* networks), and on Linux with ufw run `sudo ufw allow 8765/tcp`. Some campus or public Wi-Fi networks block devices from reaching each other. A phone hotspot works in that case.
- On a phone, translate by selecting text and tapping the **Translate** button that appears.

### Translating text

Select English text and press **Space** to translate it; press **Space** again to close the translation. This works in both the desktop window and a normal browser. When nothing is selected, Space scrolls the page as usual. While you are typing in a text field, Space types a space; there, use **Ctrl+T** in the desktop window or **Alt+T** in a browser instead.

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
