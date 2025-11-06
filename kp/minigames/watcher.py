"""
Watcher minigame: don't move when it watches.

- States: CLOSED (safe), OPEN (watching). Randomly toggles.
- If player presses keys or moves mouse while OPEN, they get a strike.
- Three strikes fail (affection -3); surviving 30s wins and sets flag.
"""
from __future__ import annotations

import random
import time
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController


class WatcherWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Watcher")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=420, height=280, bg="#0b0b0f", highlightthickness=0)
        self.canvas.pack()

        self.open = False
        self.strikes = 0
        self.start_time = time.time()

        self.bind_all("<Key>", self._activity)
        self.bind_all("<Motion>", self._activity)

        self._tick()

    def _draw(self):
        self.canvas.delete("all")
        w = int(self.canvas["width"]) ; h = int(self.canvas["height"]) 
        cx, cy = w // 2, h // 2
        r = min(w, h) // 3
        # Eyelids
        if self.open:
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#7aa2ff")
            self.canvas.create_oval(cx - r//2, cy - r//2, cx + r//2, cy + r//2, fill="#d8dee9", outline="")
            self.canvas.create_oval(cx - r//8, cy - r//8, cx + r//8, cy + r//8, fill="#0b0b0f", outline="")
            msg = "don't. move."
        else:
            self.canvas.create_line(cx - r, cy, cx + r, cy, fill="#7aa2ff", width=4)
            msg = "it sleeps"
        self.canvas.create_text(10, 10, anchor=tk.NW, fill="#9aa7b4", text=f"strikes: {self.strikes}/3")
        self.canvas.create_text(w//2, h-20, fill="#9aa7b4", text=msg)

    def _activity(self, event=None):
        if self.open:
            self.strikes += 1
            self.canvas.configure(bg="#200")
            self.after(80, lambda: self.canvas.configure(bg="#0b0b0f"))
            if self.strikes >= 3:
                self.state.change_affection(-3)
                tk.messagebox.showwarning("Watcher", "it saw you.")
                self.destroy()
        self._draw()

    def _tick(self):
        # Toggle state randomly
        if random.random() < 0.3:
            self.open = not self.open
        self._draw()
        # Victory condition
        if time.time() - self.start_time >= 30:
            self.state.set_flag("watcher_passed", True)
            self.state.change_affection(+2)
            tk.messagebox.showinfo("Watcher", "it blinks. you endure.")
            self.destroy()
            return
        self.after(700, self._tick)
