"""
Scene transition helpers (glitch and optional window alpha fade).

- glitch_transition: flashes background colors around a route change
- fade_transition: reduces root alpha if supported, performs change, then restores

Usage: TransitionManager(self).to(lambda: self._navigate_impl(route))
"""
from __future__ import annotations

import tkinter as tk
from typing import Callable


class TransitionManager:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root

    def glitch_transition(self, action: Callable[[], None]) -> None:
        colors = ["#ffffff", "#0b0b0f", "#ffffff", "#0b0b0f"]
        i = 0

        def step():
            nonlocal i
            if i < len(colors):
                self.root.configure(bg=colors[i])
                i += 1
                self.root.after(60, step)
            else:
                action()
                self.root.configure(bg="#0b0b0f")
        step()

    def fade_transition(self, action: Callable[[], None]) -> None:
        # Best-effort: some platforms may not support -alpha; guard exceptions
        try:
            alpha = self.root.attributes("-alpha") or 1.0
        except Exception:
            alpha = 1.0

        def fade_out(a=alpha):
            try:
                self.root.attributes("-alpha", a)
            except Exception:
                action(); return
            if a > 0.2:
                self.root.after(20, lambda: fade_out(a - 0.08))
            else:
                action()
                fade_in(0.2)

        def fade_in(a):
            try:
                self.root.attributes("-alpha", a)
            except Exception:
                return
            if a < 1.0:
                self.root.after(20, lambda: fade_in(a + 0.08))

        fade_out()

    def to(self, action: Callable[[], None], *, glitch: bool = True, fade: bool = False) -> None:
        if fade:
            self.fade_transition(action)
        elif glitch:
            self.glitch_transition(action)
        else:
            action()
