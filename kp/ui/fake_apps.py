"""
Fake desktop apps used by the sandbox desktop emulator.

Apps:
- NotesApp: text editor with occasional corruption/whispers
- ClockApp: time display with glitch effects
- BrowserApp: fake browser with pre-canned eerie pages

All apps are self-contained Toplevel windows and do not perform any network or
filesystem writes (beyond normal user edits in the UI for Notes which are not persisted).
"""
from __future__ import annotations

import datetime as dt
import random
import tkinter as tk


class BaseApp(tk.Toplevel):
    def __init__(self, master: tk.Misc, title: str) -> None:
        super().__init__(master)
        self.title(title)
        self.configure(bg="#0b0b0f")
        self.resizable(True, True)


class NotesApp(BaseApp):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, "Notes")
        self.text = tk.Text(self, wrap="word", bg="#0d0f12", fg="#c7d0da", insertbackground="#7aa2ff")
        self.text.pack(fill=tk.BOTH, expand=True)
        self.status = tk.Label(self, text="", anchor=tk.W, bg="#111", fg="#bbb")
        self.status.pack(fill=tk.X)
        self._ambient()

    def _ambient(self) -> None:
        # Occasionally corrupt some characters or inject whispers
        if random.random() < 0.2:
            idx = self.text.index("insert")
            try:
                line = self.text.get("insert linestart", "insert lineend")
                if line:
                    i = random.randrange(0, len(line))
                    corrupted = line[:i] + random.choice(["#", "?", "~", "␦"]) + line[i + 1 :]
                    self.text.delete("insert linestart", "insert lineend")
                    self.text.insert("insert linestart", corrupted)
            except Exception:
                pass
        if random.random() < 0.15:
            self.text.insert(tk.END, "\n[whisper] it's behind the words\n")
        self.after(1500, self._ambient)


class ClockApp(BaseApp):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, "Clock")
        self.label = tk.Label(self, text="", font=("Consolas", 28), bg="#0b0b0f", fg="#c7d0da")
        self.label.pack(fill=tk.BOTH, expand=True)
        self._tick()

    def _tick(self) -> None:
        now = dt.datetime.now().strftime("%H:%M:%S")
        if random.random() < 0.2:
            # Glitch flip
            now = now[::-1]
        self.label.config(text=now)
        self.after(500, self._tick)


class BrowserApp(BaseApp):
    PAGES = {
        "home": "welcome to NULLNET\nchoose: /logs /echo /eyes",
        "logs": "2025-11-05 02:11 faint tapping\n2025-11-06 03:44 whisper resolves into your name",
        "echo": "say something. it returns changed.",
        "eyes": "they open when you type the wrong word.",
    }

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, "Browser")
        top = tk.Frame(self, bg="#0b0b0f")
        top.pack(fill=tk.X)
        tk.Label(top, text="URL:", bg="#0b0b0f", fg="#bbb").pack(side=tk.LEFT)
        self.entry = tk.Entry(top, bg="#111", fg="#c7d0da", insertbackground="#7aa2ff")
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self._go)
        self.view = tk.Text(self, wrap="word", bg="#0d0f12", fg="#c7d0da")
        self.view.pack(fill=tk.BOTH, expand=True)
        self._render("home")

    def _go(self, event=None):
        path = self.entry.get().strip(" /") or "home"
        self._render(path)

    def _render(self, path: str) -> None:
        text = self.PAGES.get(path, "404: the page watches you back")
        if path == "echo" and random.random() < 0.5:
            text += "\n\n[echo] you shouldn't have said that."
        self.view.delete("1.0", tk.END)
        self.view.insert("1.0", text)
