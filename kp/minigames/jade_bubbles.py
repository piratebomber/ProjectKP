"""
Jade the Jellyfish: bubble pop minigame with glitch pulses.
"""
from __future__ import annotations

import random
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController


class JadeBubblesWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Jade - Bubbles")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=480, height=320, bg="#0b0b0f", highlightthickness=0)
        self.canvas.pack()
        self.bubbles: list[int] = []
        self.score = 0
        self.target = 10

        self._spawn()
        self.canvas.bind("<Button-1>", self._pop)
        self._glitch()

    def _spawn(self):
        # Spawn bubbles
        self.canvas.delete("all")
        self.bubbles = []
        for _ in range(6):
            x = random.randint(30, 450)
            y = random.randint(30, 290)
            r = random.randint(10, 20)
            b = self.canvas.create_oval(x-r, y-r, x+r, y+r, outline="#7aa2ff")
            self.bubbles.append(b)
        self.canvas.create_text(10, 10, anchor=tk.NW, fill="#9aa7b4", text=f"score: {self.score}/{self.target}")

    def _pop(self, event):
        items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        for it in items:
            if it in self.bubbles:
                self.canvas.delete(it)
                self.bubbles.remove(it)
                self.score += 1
                if self.score >= self.target:
                    self.state.set_flag("jade_cleared", True)
                    self.state.change_affection(+2)
                    tk.messagebox.showinfo("Jade", "the water stills.")
                    self.destroy()
                    return
                if not self.bubbles:
                    self.after(400, self._spawn)
                break

    def _glitch(self):
        # Visual pulse based on intensity
        if self.cfg.horror.imagery_intensity >= 2 and random.random() < 0.3:
            self.canvas.configure(bg="#0f0f13")
            self.after(100, lambda: self.canvas.configure(bg="#0b0b0f"))
        self.after(800, self._glitch)
