"""
Maze minigame implemented with Tkinter Canvas.

Features:
- Randomized DFS maze generation
- Player-controlled square navigates to exit
- Light horror: idle flicker and whisper text on collisions
- On win, sets state flag `maze_won`
"""
from __future__ import annotations

import random
import tkinter as tk
from typing import List, Tuple

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController

Cell = Tuple[int, int]


class MazeWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Maze")
        self.resizable(False, False)

        rows = max(5, cfg.minigames.maze.rows)
        cols = max(5, cfg.minigames.maze.cols)
        size = max(10, cfg.minigames.maze.cell_size)
        self.rows, self.cols, self.size = rows, cols, size

        self.canvas = tk.Canvas(self, width=cols * size, height=rows * size, bg="#0d0f12", highlightthickness=0)
        self.canvas.pack()

        self.grid = [[{"N": True, "S": True, "E": True, "W": True, "V": False} for _ in range(cols)] for _ in range(rows)]
        self._generate()
        self.player = [0, 0]
        self.exit = (rows - 1, cols - 1)

        self.bind("<Key>", self._on_key)
        self._render()
        self._ambient()

    def _neighbors(self, r: int, c: int) -> List[Tuple[int, int, str, str]]:
        neigh = []
        if r > 0:
            neigh.append((r - 1, c, "N", "S"))
        if r < self.rows - 1:
            neigh.append((r + 1, c, "S", "N"))
        if c > 0:
            neigh.append((r, c - 1, "W", "E"))
        if c < self.cols - 1:
            neigh.append((r, c + 1, "E", "W"))
        random.shuffle(neigh)
        return neigh

    def _generate(self) -> None:
        # Depth-first search backtracker
        stack = [(0, 0)]
        self.grid[0][0]["V"] = True
        while stack:
            r, c = stack[-1]
            options = [(nr, nc, w, ow) for (nr, nc, w, ow) in self._neighbors(r, c) if not self.grid[nr][nc]["V"]]
            if options:
                nr, nc, w, ow = random.choice(options)
                self.grid[r][c][w] = False
                self.grid[nr][nc][ow] = False
                self.grid[nr][nc]["V"] = True
                stack.append((nr, nc))
            else:
                stack.pop()

    def _render(self) -> None:
        self.canvas.delete("all")
        s = self.size
        for r in range(self.rows):
            for c in range(self.cols):
                x, y = c * s, r * s
                cell = self.grid[r][c]
                if cell["N"]:
                    self.canvas.create_line(x, y, x + s, y, fill="#2c3542")
                if cell["S"]:
                    self.canvas.create_line(x, y + s, x + s, y + s, fill="#2c3542")
                if cell["W"]:
                    self.canvas.create_line(x, y, x, y + s, fill="#2c3542")
                if cell["E"]:
                    self.canvas.create_line(x + s, y, x + s, y + s, fill="#2c3542")
        # Exit cell highlight
        ex, ey = self.exit[1] * s + s // 2, self.exit[0] * s + s // 2
        self.canvas.create_oval(ex - 6, ey - 6, ex + 6, ey + 6, fill="#8fff7a", outline="")
        # Player
        px, py = self.player[1] * s + s // 2, self.player[0] * s + s // 2
        self.canvas.create_rectangle(px - 6, py - 6, px + 6, py + 6, fill="#7aa2ff", outline="")

    def _can_move(self, dr: int, dc: int) -> bool:
        r, c = self.player
        nr, nc = r + dr, c + dc
        if nr < 0 or nr >= self.rows or nc < 0 or nc >= self.cols:
            return False
        if dr == -1 and self.grid[r][c]["N"]:
            return False
        if dr == 1 and self.grid[r][c]["S"]:
            return False
        if dc == -1 and self.grid[r][c]["W"]:
            return False
        if dc == 1 and self.grid[r][c]["E"]:
            return False
        return True

    def _on_key(self, event) -> None:
        key = event.keysym
        moved = False
        if key in ("Up", "w", "W") and self._can_move(-1, 0):
            self.player[0] -= 1
            moved = True
        elif key in ("Down", "s", "S") and self._can_move(1, 0):
            self.player[0] += 1
            moved = True
        elif key in ("Left", "a", "A") and self._can_move(0, -1):
            self.player[1] -= 1
            moved = True
        elif key in ("Right", "d", "D") and self._can_move(0, 1):
            self.player[1] += 1
            moved = True
        if moved:
            self._render()
            if tuple(self.player) == self.exit:
                self.state.set_flag("maze_won", True)
                tk.messagebox.showinfo("Maze", "you found the exit.")
                self.destroy()
        else:
            # Bump into a wall: slight negative affection for tension
            self.state.change_affection(-1)

    def _ambient(self) -> None:
        # Flicker effect
        self.canvas.configure(bg="#0f0f13")
        self.after(100, lambda: self.canvas.configure(bg="#0d0f12"))
        self.after(1200, self._ambient)
