"""
Kinito World scene.

A canvas-based scene with minimalistic ambience and occasional glitch effects.
- Periodically inverts colors briefly
- Displays cryptic messages based on affection and flags
- Lets you "pet" the companion by clicking, affecting mood
"""
from __future__ import annotations

import random
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController
from ..assets.generator import make_noise_bg


class KinitoWorld(tk.Frame):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master, bg="#0b0b0f")
        self.bus = bus
        self.state = state
        self.cfg = cfg

        self.canvas = tk.Canvas(self, bg="#0b0b0f", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self._render())
        self.canvas.bind("<Button-1>", self._on_click)

        self.msg_id: int | None = None
        self.glitching = False
        self._bg_imgtk = None
        self._bg_item = None

        # Ambient loop
        self.after(5000, self._ambient)

    def _render(self) -> None:
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 600

        # Background noise texture
        self._bg_imgtk = make_noise_bg((w, h), tint="#0b0b0f", strength=0.15, scale=12)
        self._bg_item = self.canvas.create_image(0, 0, anchor=tk.NW, image=self._bg_imgtk)

        # Companion: a simple circle with eyes that track mouse position
        mx, my = self.winfo_pointerxy()
        rx = self.winfo_rootx()
        ry = self.winfo_rooty()
        mx -= rx
        my -= ry

        cx, cy, r = w // 2, h // 2, min(w, h) // 6
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#1c2230", outline="#2d3a4c", width=3)

        # Eyes
        eye_offset_x = r // 3
        eye_offset_y = -r // 4
        eye_r = r // 6
        # Pupils following mouse
        def pupil_pos(ex, ey):
            dx, dy = mx - ex, my - ey
            mag = max(1, (dx * dx + dy * dy) ** 0.5)
            scale = min(1.0, r * 0.25 / mag)
            return ex + dx * scale, ey + dy * scale

        ex1, ey1 = cx - eye_offset_x, cy + eye_offset_y
        ex2, ey2 = cx + eye_offset_x, cy + eye_offset_y
        px1, py1 = pupil_pos(ex1, ey1)
        px2, py2 = pupil_pos(ex2, ey2)

        self.canvas.create_oval(ex1 - eye_r, ey1 - eye_r, ex1 + eye_r, ey1 + eye_r, fill="#d8dee9", outline="")
        self.canvas.create_oval(ex2 - eye_r, ey2 - eye_r, ex2 + eye_r, ey2 + eye_r, fill="#d8dee9", outline="")
        self.canvas.create_oval(px1 - eye_r // 2, py1 - eye_r // 2, px1 + eye_r // 2, py1 + eye_r // 2, fill="#1c2230", outline="")
        self.canvas.create_oval(px2 - eye_r // 2, py2 - eye_r // 2, px2 + eye_r // 2, py2 + eye_r // 2, fill="#1c2230", outline="")

        # Affection indicator
        aff = self.state.state.pet.affection
        self.canvas.create_text(10, 10, anchor=tk.NW, fill="#9aa7b4", text=f"affection: {aff}")

        # Message slot
        if self.msg_id is None:
            self.msg_id = self.canvas.create_text(w // 2, h - 40, fill="#7aa2ff", text="", font=("Consolas", 12))
        self._update_message()

    def _update_message(self) -> None:
        messages = []
        aff = self.state.state.pet.affection
        if aff >= 30:
            messages.append("i can hear your clicks, they are kind")
        elif aff <= -30:
            messages.append("the grid shifts, hold your breath")
        else:
            messages.append("we float in the quiet middle")
        if self.state.state.flags.get("maze_won"):
            messages.append("you mapped the corridor. good.")
        if self.state.state.flags.get("terminal_unlocked"):
            messages.append("the door responds to your voice.")
        text = " | ".join(messages)
        if self.msg_id is not None:
            self.canvas.itemconfigure(self.msg_id, text=text)

    def _on_click(self, event) -> None:
        # Pet the companion: increase affection slightly and blink
        self.state.change_affection(+1)
        self._blink()

    def _blink(self) -> None:
        if self.glitching:
            return
        self.glitching = True
        orig = self.canvas["bg"]
        self.canvas.configure(bg="#f0f0f0")
        self.after(80, lambda: (self.canvas.configure(bg=orig), self._end_glitch()))

    def _end_glitch(self) -> None:
        self.glitching = False

    def _ambient(self) -> None:
        # Occasionally spawn a longer glitch
        if random.random() < 0.25 and not self.glitching:
            self.glitching = True
            orig = self.canvas["bg"]
            self.canvas.configure(bg="#ffffff")
            self.after(120, lambda: self.canvas.configure(bg="#0b0b0f"))
            self.after(240, lambda: self.canvas.configure(bg="#ffffff"))
            self.after(360, lambda: (self.canvas.configure(bg=orig), self._end_glitch()))
        self._update_message()
        self.after(5000, self._ambient)
