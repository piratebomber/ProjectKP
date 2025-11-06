"""
Sam the Sea Anemone: memory pattern minigame (Simon-like).
"""
from __future__ import annotations

import random
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController


class SamMemoryWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Sam - Memory")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=360, height=360, bg="#0b0b0f", highlightthickness=0)
        self.canvas.pack()
        self.seq: list[int] = []
        self.input: list[int] = []
        self.buttons = []

        # Create 4 colored pads
        colors = ["#7aa2ff", "#8fff7a", "#ff6a6a", "#f7e06b"]
        for i, c in enumerate(colors):
            r = i // 2; k = i % 2
            x = 40 + k * 160
            y = 40 + r * 160
            pad = self.canvas.create_rectangle(x, y, x+120, y+120, fill=c, outline="#1f2a36")
            self.canvas.tag_bind(pad, "<Button-1>", lambda e, idx=i: self._press(idx))
            self.buttons.append(pad)

        self.after(500, self._next_round)

    def _flash(self, idx: int):
        # Brighten briefly
        c = self.canvas.itemcget(self.buttons[idx], "fill")
        self.canvas.itemconfigure(self.buttons[idx], fill="#ffffff")
        self.after(200, lambda: self.canvas.itemconfigure(self.buttons[idx], fill=c))

    def _play_seq(self, i=0):
        if i >= len(self.seq):
            return
        self._flash(self.seq[i])
        self.after(500, lambda: self._play_seq(i+1))

    def _next_round(self):
        self.input.clear()
        self.seq.append(random.randrange(0, 4))
        self._play_seq()

    def _press(self, idx: int):
        self._flash(idx)
        self.input.append(idx)
        if self.input[-1] != self.seq[len(self.input)-1]:
            self.state.change_affection(-1)
            tk.messagebox.showwarning("Sam", "wrong.. sam sinks.")
            self.destroy()
            return
        if len(self.input) == len(self.seq):
            if len(self.seq) >= 6:
                self.state.set_flag("sam_cleared", True)
                self.state.change_affection(+2)
                tk.messagebox.showinfo("Sam", "good. you remember.")
                self.destroy()
            else:
                self.after(600, self._next_round)
