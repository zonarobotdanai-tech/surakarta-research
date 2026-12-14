"""Research Tracker -- a small local app to follow the 3-week learning plan.

Runs on Windows, Linux and macOS with plain Python 3 (no packages needed).

Run:  python app.py            (desktop window if pywebview is installed,
                                otherwise the default browser)
      python app.py --browser  (always open in the default browser; use Alt+T)
      python app.py --server   (server only, then open the printed URL yourself)
      python app.py --port N   (use another port; default 8765)
      python app.py --lan      (also reachable from a phone on the same Wi-Fi;
                                prints the address and access key to use)
Launchers: "Research Tracker.bat" (Windows), ./start.sh (Linux/macOS).

Everything stays on this computer except two things:
  * selected text you choose to translate is sent to Google Translate
    (fallback: MyMemory) and single words to dictionaryapi.dev;
  * PDFs you choose to download are fetched from their source sites.
"""

import json
import re
import secrets
import shutil
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
VENDOR = ROOT / "vendor"
LIBRARY = ROOT / "library"
DATA = ROOT / "data"
BACKUPS = DATA / "backups"
SEED = DATA / "seed.json"
STATE = DATA / "state.json"
LAN_KEY_FILE = DATA / "lan_key.txt"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ResearchTracker/1.0"
MAX_PDF = 80 * 1024 * 1024
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")

MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".ftl": "text/plain; charset=utf-8",
    ".pdf": "application/pdf",
    ".wasm": "application/wasm",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".ttf": "font/ttf",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
}
STATIC_ROOTS = {"web": WEB, "vendor": VENDOR, "library": LIBRARY}

MODE = "browser"
LAN_KEY = ""  # set with --lan; other devices must present it once
LOCAL_IPS = {"127.0.0.1", "::1", "::ffff:127.0.0.1"}
_state_lock = threading.Lock()


# --------------------------------------------------------------------------
#  Helpers
# --------------------------------------------------------------------------
def http_get(url, timeout=30, limit=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(limit) if limit else r.read()


def lan_key():
    """Access key for other devices; kept between runs so the phone stays signed in."""
    if LAN_KEY_FILE.exists():
        key = LAN_KEY_FILE.read_text(encoding="utf-8").strip()
        if re.fullmatch(r"[A-Za-z0-9_-]{16,}", key):
            return key
    key = secrets.token_urlsafe(12)
    LAN_KEY_FILE.write_text(key, encoding="utf-8")
    return key


def lan_ips():
    """This computer's addresses on the local network (best effort)."""
    ips = set()
    try:  # UDP connect sends nothing; it only picks the outgoing interface
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith("127."))


def library_files():
    return sorted(p.stem for p in LIBRARY.glob("*.pdf"))


def all_resources(state=None):
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    res = list(seed.get("resources", []))
    if state is None and STATE.exists():
        state = json.loads(STATE.read_text(encoding="utf-8"))
    if state:
        res += state.get("customResources", [])
    return {r["id"]: r for r in res}


def save_state(body: bytes):
    data = json.loads(body.decode("utf-8"))  # validate before writing
    if not isinstance(data, dict):
        raise ValueError("state must be an object")
    with _state_lock:
        BACKUPS.mkdir(parents=True, exist_ok=True)
        daily = BACKUPS / f"state-{date.today().isoformat()}.json"
        if STATE.exists() and not daily.exists():
            shutil.copy2(STATE, daily)
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(STATE)


# --------------------------------------------------------------------------
#  Translation and dictionary
# --------------------------------------------------------------------------
def _chunks(text, size):
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?;:])\s+", text):
        while len(sent) > size:
            parts.append(sent[:size])
            sent = sent[size:]
        if len(cur) + len(sent) + 1 > size and cur:
            parts.append(cur)
            cur = sent
        else:
            cur = (cur + " " + sent).strip()
    if cur:
        parts.append(cur)
    return parts


def _google(text, sl, tl):
    out = []
    for chunk in _chunks(text, 1200):
        q = urllib.parse.urlencode({"client": "gtx", "sl": sl, "tl": tl, "dt": "t", "q": chunk})
        data = json.loads(http_get("https://translate.googleapis.com/translate_a/single?" + q, 20))
        out.append("".join(seg[0] for seg in data[0] if seg and seg[0]))
    return " ".join(out)


def _mymemory(text, sl, tl):
    out = []
    for chunk in _chunks(text, 450):
        q = urllib.parse.urlencode({"q": chunk, "langpair": f"{sl}|{tl}"})
        data = json.loads(http_get("https://api.mymemory.translated.net/get?" + q, 20))
        out.append(data["responseData"]["translatedText"])
    return " ".join(out)


def translate(text, sl="en", tl="id"):
    text = text.strip()[:5000]
    if not text:
        return {"translation": "", "provider": ""}
    errors = []
    for name, fn in (("Google Translate", _google), ("MyMemory", _mymemory)):
        try:
            return {"translation": fn(text, sl, tl), "provider": name}
        except Exception as ex:  # try the next provider
            errors.append(f"{name}: {ex}")
    return {"error": "Translation failed (are you online?)", "details": errors}


def define(word):
    word = word.strip().lower()
    if not re.fullmatch(r"[a-z][a-z'\-]{0,40}", word):
        return {"found": False}
    try:
        data = json.loads(http_get("https://api.dictionaryapi.dev/api/v2/entries/en/" + urllib.parse.quote(word), 15))
    except urllib.error.HTTPError as ex:
        if ex.code == 404:
            return {"found": False}
        return {"found": False, "error": str(ex)}
    except Exception as ex:
        return {"found": False, "error": str(ex)}
    entry = data[0] if isinstance(data, list) and data else {}
    phonetic = entry.get("phonetic") or next((p.get("text") for p in entry.get("phonetics", []) if p.get("text")), "")
    meanings = []
    for m in entry.get("meanings", [])[:3]:
        defs = [{"definition": d.get("definition", ""), "example": d.get("example", "")}
                for d in m.get("definitions", [])[:2]]
        meanings.append({"pos": m.get("partOfSpeech", ""), "defs": defs})
    return {"found": True, "word": entry.get("word", word), "phonetic": phonetic, "meanings": meanings}


# --------------------------------------------------------------------------
#  PDFs
# --------------------------------------------------------------------------
def download_pdf(res_id):
    if not ID_RE.match(res_id):
        return {"error": "bad id"}
    res = all_resources().get(res_id)
    if not res or not res.get("pdf"):
        return {"error": "This resource has no direct PDF link."}
    url = res["pdf"]
    if not url.startswith(("http://", "https://")):
        return {"error": "bad url"}
    try:
        data = http_get(url, timeout=90, limit=MAX_PDF + 1)
    except Exception as ex:
        return {"error": f"Download failed: {ex}"}
    if not data.startswith(b"%PDF"):
        return {"error": "The site did not return a PDF (it may block automatic downloads). "
                         "Use 'Open source', download it in your browser, then 'Import PDF'."}
    if len(data) > MAX_PDF:
        return {"error": "PDF is too large."}
    (LIBRARY / f"{res_id}.pdf").write_bytes(data)
    return {"ok": True, "size": len(data)}


def import_pdf(res_id, body):
    if not ID_RE.match(res_id):
        return {"error": "bad id"}
    if not body.startswith(b"%PDF"):
        return {"error": "That file is not a PDF."}
    (LIBRARY / f"{res_id}.pdf").write_bytes(body)
    return {"ok": True, "size": len(body)}


# --------------------------------------------------------------------------
#  HTTP server
# --------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "ResearchTracker/1.0"

    def log_message(self, fmt, *args):  # keep the console quiet
        pass

    # ---- responses ----
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_PDF:
            raise ValueError("body too large")
        return self.rfile.read(n) if n else b""

    def _json_body(self):
        return json.loads(self._body().decode("utf-8") or "{}")

    # ---- access from other devices (--lan) ----
    def _is_local(self):
        return self.client_address[0] in LOCAL_IPS

    def _cookie_key(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            name, _, value = part.strip().partition("=")
            if name == "rt_key":
                return value
        return ""

    def _authorized(self):
        """Local requests always pass. Other devices need the key: once in the URL
        (?key=...), which is then stored in a cookie."""
        if self._is_local():
            return True
        if not LAN_KEY:
            self._send(403, {"error": "forbidden"})
            return False
        if secrets.compare_digest(self._cookie_key().encode(), LAN_KEY.encode()):
            return True
        u = urllib.parse.urlparse(self.path)
        given = urllib.parse.parse_qs(u.query).get("key", [""])[0]
        if self.command == "GET" and secrets.compare_digest(given.encode(), LAN_KEY.encode()):
            self.send_response(303)
            self.send_header("Location", u.path or "/")
            self.send_header("Set-Cookie", f"rt_key={LAN_KEY}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return False
        body = ("<!DOCTYPE html><meta name=viewport content='width=device-width'>"
                "<body style='font-family:sans-serif;padding:24px'><h3>Research Tracker</h3>"
                "<p>Access key needed. Open the full address shown on the computer "
                "(it ends with <code>?key=...</code>).</p>").encode("utf-8")
        self._send(401, body, "text/html; charset=utf-8")
        return False

    # ---- static files ----
    def _static(self, path):
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if path in ("/", "/index.html"):
            file = WEB / "index.html"
        else:
            parts = path.lstrip("/").split("/", 1)
            root = STATIC_ROOTS.get(parts[0])
            if not root or len(parts) < 2:
                return self._send(404, {"error": "not found"})
            file = (root / urllib.parse.unquote(parts[1])).resolve()
            if root.resolve() not in file.parents:
                return self._send(403, {"error": "forbidden"})
        if not file.is_file():
            return self._send(404, {"error": "not found"})
        self._send(200, file.read_bytes(), MIME.get(file.suffix.lower(), "application/octet-stream"))

    # ---- routes ----
    def do_GET(self):
        if not self._authorized():
            return
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/api/bootstrap":
                seed = json.loads(SEED.read_text(encoding="utf-8"))
                state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else None
                mode = MODE if self._is_local() else "remote"  # a phone is never the desktop window
                return self._send(200, {"seed": seed, "state": state, "files": library_files(), "mode": mode})
            if u.path == "/api/define":
                return self._send(200, define(q.get("word", [""])[0]))
            return self._static(u.path)
        except Exception as ex:
            self._send(500, {"error": str(ex)})

    def do_PUT(self):
        if not self._authorized():
            return
        try:
            if self.path == "/api/state":
                save_state(self._body())
                return self._send(200, {"ok": True})
            self._send(404, {"error": "not found"})
        except Exception as ex:
            self._send(400, {"error": str(ex)})

    def do_POST(self):
        if not self._authorized():
            return
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/api/state":  # sendBeacon on window close
                save_state(self._body())
                return self._send(200, {"ok": True})
            if u.path == "/api/translate":
                b = self._json_body()
                return self._send(200, translate(b.get("text", ""), b.get("from", "en"), b.get("to", "id")))
            if u.path == "/api/download":
                r = download_pdf(self._json_body().get("id", ""))
                return self._send(200 if r.get("ok") else 400, r)
            if u.path == "/api/import":
                r = import_pdf(q.get("id", [""])[0], self._body())
                return self._send(200 if r.get("ok") else 400, r)
            if u.path == "/api/open":
                if not self._is_local():  # would open a browser on the computer, not the phone
                    return self._send(403, {"error": "forbidden"})
                url = self._json_body().get("url", "")
                if url.startswith(("http://", "https://")):
                    webbrowser.open(url)
                    return self._send(200, {"ok": True})
                return self._send(400, {"error": "bad url"})
            self._send(404, {"error": "not found"})
        except Exception as ex:
            self._send(400, {"error": str(ex)})


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # PDF.js opens many connections at once (default is 5)
    daemon_threads = True


def start_server(port=8765, lan=False, fallback=True):
    """Start the server in a background thread and return it.
    lan=True also accepts other devices (they need LAN_KEY). Used by main() and control.py."""
    global LAN_KEY
    for d in (LIBRARY, DATA):
        d.mkdir(parents=True, exist_ok=True)
    host = "0.0.0.0" if lan else "127.0.0.1"
    # set before the server starts, so no request sees a stale key
    LAN_KEY = lan_key() if lan else ""
    try:
        server = Server((host, port), Handler)
    except OSError:
        if not fallback:
            raise
        server = Server((host, 0), Handler)  # port busy: pick a free one
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def stop_server(server):
    server.shutdown()
    server.server_close()


def phone_urls(port):
    return [f"http://{ip}:{port}/?key={LAN_KEY}" for ip in lan_ips()]


def main():
    global MODE
    port = 8765 if "--port" not in sys.argv else int(sys.argv[sys.argv.index("--port") + 1])
    lan = "--lan" in sys.argv
    server = start_server(port, lan)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    if lan:
        print("\nOpen on your phone (same Wi-Fi as this computer):")
        for u in phone_urls(port) or [f"http://<this computer's IP>:{port}/?key={LAN_KEY}"]:
            print(f"   {u}")
        print("Keep this address private: anyone with it can change your data.")
        print(f"If the phone cannot connect, allow TCP port {port} in the firewall.\n", flush=True)

    want_browser = "--browser" in sys.argv or "--server" in sys.argv
    if not want_browser:
        try:
            import webview  # pywebview: native window (WebView2 on Windows, GTK/Qt on Linux)
            MODE = "app"
            webview.create_window("Research Tracker", url, width=1440, height=920, min_size=(1000, 640))
            # private_mode=False keeps the reader's last page per PDF between sessions
            webview.start(private_mode=False, storage_path=str(DATA / "webview"))
            server.shutdown()
            return
        except Exception as ex:
            MODE = "browser"
            print(f"Desktop window not available ({ex}); opening the browser instead.")
    print(f"Research Tracker running at {url}  (press Ctrl+C to stop)")
    if "--server" not in sys.argv:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
