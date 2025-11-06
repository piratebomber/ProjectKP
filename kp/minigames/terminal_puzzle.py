"""
Terminal-style typing puzzle minigame.

Features:
- Prompt asks for a target phrase from config
- Text widget captures input and compares in real-time
- On success, sets state flag `terminal_unlocked`
- Subtle ambience: cursor blink and sporadic warning text
"""
from __future__ import annotations

import random
import tkinter as tk

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController


class TerminalPuzzleWindow(tk.Toplevel):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, cfg: Config) -> None:
        super().__init__(master)
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.title("Terminal Puzzle")
        self.resizable(True, True)

        self.prompt = cfg.minigames.terminal_puzzle.prompt
        self.target = cfg.minigames.terminal_puzzle.target_phrase

        self.text = tk.Text(self, bg="#0b0b0f", fg="#c7d0da", insertbackground="#7aa2ff", height=12, width=80)
        self.text.pack(fill=tk.BOTH, expand=True)
        self.text.insert("1.0", f"{self.prompt} \n")
        self.text.mark_set("insert", "2.0")
        self.text.focus_set()
        self.text.bind("<KeyRelease>", self._on_key)

        self.status = tk.Label(self, text="", anchor=tk.W, bg="#111", fg="#bbb")
        self.status.pack(fill=tk.X)

        self._ambient()

    def _on_key(self, event) -> None:
        # Extract user input after the prompt line
        content = self.text.get("2.0", tk.END).strip().upper()
        target = self.target.upper()
        if content == target:
            self.status.config(text="ACCESS GRANTED")
            self.state.set_flag("terminal_unlocked", True)
            self.state.change_affection(+2)
            self.after(500, self.destroy)
        else:
            # Partial progress feedback
            ok = 0
            for a, b in zip(content, target):
                if a == b:
                    ok += 1
                else:
                    break
            self.status.config(text=f"progress: {ok}/{len(target)}")

    def _ambient(self) -> None:
        # Occasionally inject a subtle warning line to unnerve
        if random.random() < 0.15:
            self.text.insert(tk.END, "\n[warn] link unstable...\n")
        self.after(1500, self._ambient)
