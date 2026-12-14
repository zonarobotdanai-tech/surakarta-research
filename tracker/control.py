"""Research Tracker -- server control panel.

A small window with buttons to start/stop the server, pick the port,
allow a phone on the same Wi-Fi, and open the app.

Run:  python control.py
Needs only Python 3 with Tkinter (included on Windows and macOS;
on Debian/Ubuntu: sudo apt install python3-tk).
"""

import sys
import time
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

import app

GREEN, RED, GREY = "#1f9d55", "#d64545", "#8a8f9c"


class Control(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Research Tracker - Server")
        self.resizable(False, False)
        self.server = None

        self.port = tk.StringVar(value="8765")
        self.lan = tk.BooleanVar(value=False)
        self.phone = tk.StringVar(value="")

        pad = {"padx": 12, "pady": 6}
        root = ttk.Frame(self, padding=8)
        root.grid(sticky="nsew")

        # status line
        top = ttk.Frame(root)
        top.grid(row=0, column=0, columnspan=2, sticky="we", **pad)
        self.dot = tk.Canvas(top, width=16, height=16, highlightthickness=0)
        self.dot.pack(side="left")
        self.dot_id = self.dot.create_oval(2, 2, 14, 14, fill=GREY, outline="")
        self.status = ttk.Label(top, text="Stopped", font=("TkDefaultFont", 11, "bold"))
        self.status.pack(side="left", padx=8)

        # settings
        port_row = ttk.Frame(root)
        port_row.grid(row=1, column=0, columnspan=2, sticky="w", **pad)
        ttk.Label(port_row, text="Port").pack(side="left")
        self.port_entry = ttk.Entry(port_row, textvariable=self.port, width=8)
        self.port_entry.pack(side="left", padx=8)
        self.lan_check = ttk.Checkbutton(root, text="Allow phone access (same Wi-Fi)",
                                         variable=self.lan, command=self.on_lan_toggle)
        self.lan_check.grid(row=2, column=0, columnspan=2, sticky="w", **pad)

        # main buttons
        btns = ttk.Frame(root)
        btns.grid(row=3, column=0, columnspan=2, sticky="we", **pad)
        self.start_btn = ttk.Button(btns, text="▶  Start", width=12, command=self.start)
        self.stop_btn = ttk.Button(btns, text="■  Stop", width=12, command=self.stop)
        self.open_btn = ttk.Button(btns, text="Open on this PC", width=16, command=self.open_local)
        self.start_btn.pack(side="left")
        self.stop_btn.pack(side="left", padx=6)
        self.open_btn.pack(side="left")

        # phone address
        self.phone_box = ttk.LabelFrame(root, text="Open on your phone", padding=8)
        self.phone_box.grid(row=4, column=0, columnspan=2, sticky="we", **pad)
        self.phone_entry = ttk.Entry(self.phone_box, textvariable=self.phone, width=48, state="readonly")
        self.phone_entry.grid(row=0, column=0, columnspan=2, sticky="we")
        ttk.Button(self.phone_box, text="Copy address", command=self.copy_phone).grid(row=1, column=0, sticky="w", pady=(6, 0))
        ttk.Button(self.phone_box, text="New key (sign out phones)", command=self.new_key).grid(row=1, column=1, sticky="e", pady=(6, 0))
        self.phone_hint = ttk.Label(self.phone_box, foreground=GREY, wraplength=380, justify="left", text=(
            "The phone must be on the same Wi-Fi. Keep the address private: anyone with it "
            "can change your data. If it does not load, allow the port in the firewall."))
        self.phone_hint.grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 0))

        # log
        self.log = tk.Text(root, height=7, width=58, state="disabled", relief="flat",
                           background="#f4f5f8", font=("TkFixedFont", 9))
        self.log.grid(row=5, column=0, columnspan=2, **pad)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.refresh()
        self.say("Press Start to run the server.")

    # ---- helpers ----
    def say(self, msg):
        self.log.configure(state="normal")
        self.log.insert("end", time.strftime("%H:%M:%S  ") + msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def refresh(self):
        running = self.server is not None
        port = self.server.server_address[1] if running else None
        self.dot.itemconfigure(self.dot_id, fill=GREEN if running else GREY)
        if running:
            where = "this PC + phone" if self.lan.get() else "this PC only"
            self.status.configure(text=f"Running on port {port}  ({where})")
        else:
            self.status.configure(text="Stopped")
        self.start_btn.configure(state="disabled" if running else "normal")
        self.stop_btn.configure(state="normal" if running else "disabled")
        self.open_btn.configure(state="normal" if running else "disabled")
        self.port_entry.configure(state="disabled" if running else "normal")

        if running and self.lan.get():
            urls = app.phone_urls(port)
            self.phone.set(urls[0] if urls else "No network found - connect this PC to Wi-Fi")
            self.phone_box.grid()
        else:
            self.phone.set("")
            self.phone_box.grid_remove()

    # ---- actions ----
    def start(self):
        try:
            port = int(self.port.get())
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Research Tracker", "The port must be a number from 1 to 65535.")
            return
        try:
            self.server = app.start_server(port, self.lan.get(), fallback=False)
        except OSError as ex:
            self.say(f"Could not start on port {port}: {ex.strerror or ex}")
            messagebox.showerror("Research Tracker",
                                 f"Port {port} is already in use or not allowed.\nTry another port, e.g. {port + 1}.")
            return
        self.say(f"Server started on port {port}" + (" (phone access on)" if self.lan.get() else ""))
        for url in (app.phone_urls(port) if self.lan.get() else []):
            self.say(f"Phone: {url}")
        self.refresh()

    def stop(self):
        if self.server:
            app.stop_server(self.server)
            self.server = None
            self.say("Server stopped.")
        self.refresh()

    def on_lan_toggle(self):
        if self.server:  # apply right away: restart on the same port
            self.say("Phone access " + ("on" if self.lan.get() else "off") + ", restarting...")
            self.stop()
            self.start()
        else:
            self.refresh()

    def open_local(self):
        if self.server:
            webbrowser.open(f"http://127.0.0.1:{self.server.server_address[1]}/")

    def copy_phone(self):
        if self.phone.get():
            self.clipboard_clear()
            self.clipboard_append(self.phone.get())
            self.say("Phone address copied.")

    def new_key(self):
        if not messagebox.askyesno("Research Tracker", "Make a new key? Phones that are signed in will need the new address."):
            return
        app.LAN_KEY_FILE.unlink(missing_ok=True)
        app.LAN_KEY = app.lan_key()
        self.say("New key made. Open the new address on your phone.")
        self.refresh()

    def on_close(self):
        self.stop()
        self.destroy()


def main():
    Control().mainloop()


if __name__ == "__main__":
    sys.exit(main())
