"""
Trace minigame: outrun the entity.

- Grid board; player moves with arrows; entity moves toward player every turn.
- Reach the safe zone before being caught. On catch: affection -2.
- On escape: set flag and affection +2.
"""
from __future__ import annotations

import random
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController


class TraceWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Trace")
        self.resizable(False, False)

        self.rows = 12
        self.cols = 16
        self.size = 28
        self.canvas = tk.Canvas(self, width=self.cols*self.size, height=self.rows*self.size, bg="#0b0b0f", highlightthickness=0)
        self.canvas.pack()

        self.player = [0, 0]
        self.target = [self.rows-1, self.cols-1]
        self.entity = [self.rows-1, 0]

        self.bind("<Key>", self._on_key)
        self._render()

    def _render(self):
        s = self.size
        self.canvas.delete("all")
        # Grid
        for r in range(self.rows):
            for c in range(self.cols):
                x, y = c*s, r*s
                self.canvas.create_rectangle(x, y, x+s, y+s, outline="#1f2a36")
        # Safe zone
        tx, ty = self.target[1]*s + s//2, self.target[0]*s + s//2
        self.canvas.create_oval(tx-6, ty-6, tx+6, ty+6, fill="#8fff7a", outline="")
        # Entity
        ex, ey = self.entity[1]*s + s//2, self.entity[0]*s + s//2
        self.canvas.create_oval(ex-8, ey-8, ex+8, ey+8, fill="#ff6a6a", outline="")
        # Player
        px, py = self.player[1]*s + s//2, self.player[0]*s + s//2
        self.canvas.create_rectangle(px-6, py-6, px+6, py+6, fill="#7aa2ff", outline="")

    def _move_entity(self):
        # Greedy move towards player (Manhattan)
        pr, pc = self.player
        er, ec = self.entity
        dr = 1 if pr > er else -1 if pr < er else 0
        dc = 1 if pc > ec else -1 if pc < ec else 0
        # Randomize axis priority for unpredictability
        if random.random() < 0.5:
            er += dr if dr != 0 else 0
            ec += 0 if dr != 0 else dc
        else:
            ec += dc if dc != 0 else 0
            er += 0 if dc != 0 else dr
        self.entity = [max(0, min(self.rows-1, er)), max(0, min(self.cols-1, ec))]

    def _on_key(self, event):
        key = event.keysym
        moved = False
        if key in ("Up", "w", "W") and self.player[0] > 0:
            self.player[0] -= 1; moved = True
        elif key in ("Down", "s", "S") and self.player[0] < self.rows-1:
            self.player[0] += 1; moved = True
        elif key in ("Left", "a", "A") and self.player[1] > 0:
            self.player[1] -= 1; moved = True
        elif key in ("Right", "d", "D") and self.player[1] < self.cols-1:
            self.player[1] += 1; moved = True
        if moved:
            self._move_entity()
            self._render()
            if self.player == self.target:
                self.state.set_flag("trace_escaped", True)
                self.state.change_affection(+2)
                tk.messagebox.showinfo("Trace", "you slip into the safe zone.")
                self.destroy()
                return
            if self.player == self.entity:
                self.state.change_affection(-2)
                tk.messagebox.showwarning("Trace", "caught.")
                self.destroy()
                return
